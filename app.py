# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
import pandas as pd
import altair as alt
import streamlit as st

from src.i18n import DEFAULT_LOCALE, LOCALE_LABELS, t, localize_action, localize_reason_codes, localize_tier
from src.mock_data import generate_mock_incidents, make_template_csv
from src.schema import field_specs, standardize_columns
from src.quality import run_quality_checks
from src.scoring import score_incidents, make_action_list
from src.reporting import build_audit_trail, audit_trail_to_bytes, dataframe_to_csv_bytes, make_zip_bytes, make_pdf_briefing_note


APP_ID = "remabec"
SCORING_VERSION = "v0.1"


def k(page: str, name: str) -> str:
    return f"{APP_ID}__{page}__{name}"


def _localize_display(df: pd.DataFrame, locale: str) -> pd.DataFrame:
    out = df.copy()
    if "risk_tier" in out.columns:
        out["risk_tier"] = out["risk_tier"].map(lambda x: localize_tier(str(x), locale))
    if "recommended_action" in out.columns:
        out["recommended_action"] = out["recommended_action"].map(lambda x: localize_action(str(x), locale))
    if "reason_codes" in out.columns:
        out["reason_codes"] = out["reason_codes"].map(lambda x: localize_reason_codes(str(x), locale))
    return out


def _kpis(df_scored: pd.DataFrame) -> dict:
    n = len(df_scored)
    crit = int((df_scored.get("risk_tier", "") == "Critique").sum()) if n else 0
    high = int(df_scored.get("risk_tier", "").isin(["Élevé", "Critique"]).sum()) if n else 0
    overdue = int(df_scored.get("capa_overdue", False).astype(bool).sum()) if "capa_overdue" in df_scored.columns else 0
    repeats = int(df_scored.get("repeat_hazard_30d", False).astype(bool).sum()) if "repeat_hazard_30d" in df_scored.columns else 0
    return {
        "incidents": n,
        "high/critical": high,
        "critical": crit,
        "CAPA overdue": overdue,
        "repeat hazards (30d)": repeats,
    }


def main():
    st.set_page_config(page_title="Rémabec HSE MVP", layout="wide")

    locale = st.sidebar.selectbox(
        t(DEFAULT_LOCALE, "sidebar_language"),
        options=list(LOCALE_LABELS.keys()),
        format_func=lambda x: LOCALE_LABELS.get(x, x),
        index=list(LOCALE_LABELS.keys()).index(DEFAULT_LOCALE),
        key=k("sidebar", "locale"),
    )
    presenter = st.sidebar.toggle(t(locale, "sidebar_mode"), value=True, key=k("sidebar", "presenter"))

    st.title(t(locale, "app_title"))
    tabs = st.tabs(t(locale, "tabs"))

    if "df_raw" not in st.session_state:
        st.session_state["df_raw"] = generate_mock_incidents(n=500, seed=7)
        st.session_state["data_source"] = "synthetic"

    df_raw = st.session_state.get("df_raw")
    df_std, rename_map = standardize_columns(df_raw)
    df_scored = score_incidents(df_std)

    # --- Home ---
    with tabs[0]:
        st.subheader(t(locale, "kpi_title"))
        kpis = _kpis(df_scored)
        c = st.columns(5)
        for i, (kpi, val) in enumerate(kpis.items()):
            c[i].metric(str(kpi), val)

        al = make_action_list(df_scored, top_n=80)
        top_h = al["hazard_type"].value_counts().head(5).to_dict() if len(al) else {}
        st.markdown("#### Top hazards")
        if top_h:
            st.dataframe(pd.DataFrame({"hazard_type": list(top_h.keys()), "count": list(top_h.values())}), use_container_width=True, height=220)

        note_title = "Note de service — H&S / incidents" if locale != "en" else "Briefing note — H&S incidents"
        note_sub = "Démo MVP (données synthétiques) — triage incidents + CAPA et reporting audit-ready." if locale != "en" else "MVP demo (synthetic data) — incident triage + CAPA and audit-ready reporting."
        pdf = make_pdf_briefing_note(
            locale=locale,
            title=note_title,
            subtitle=note_sub,
            as_of=f"Date: {date.today().isoformat()}",
            kpis={str(k): str(v) for k, v in kpis.items()},
            top_actions=[("Top hazards", int(sum(top_h.values())))] if top_h else None,
            plan_30_60_90=[
                ("30 jours" if locale != "en" else "30 days", ["Standardiser champs incident/CAPA", "Contrôles qualité + audit trail", "Définir niveaux de gravité"]),
                ("60 jours" if locale != "en" else "60 days", ["Boucle CAPA (échéances, responsables)", "Heatmap site×danger", "Actions récurrentes"]),
                ("90 jours" if locale != "en" else "90 days", ["Automatiser exports mensuels", "Intégrer inspections", "Réduction des récurrences"]),
            ],
            disclaimer=t(locale, "disclaimer"),
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            st.download_button(t(locale, "download_briefing"), data=pdf, file_name=("remabec_note.pdf" if locale != "en" else "remabec_briefing.pdf"), mime="application/pdf", key=k("home", "brief"))

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"top_n": 80},
        )
        pack = make_zip_bytes({
            "prioritized_incidents.csv": dataframe_to_csv_bytes(_localize_display(al, locale)),
            "audit_trail.json": audit_trail_to_bytes(audit),
        })
        with c2:
            st.download_button(t(locale, "download_pack"), data=pack, file_name="remabec_pack.zip", mime="application/zip", key=k("home", "pack"))

        if presenter:
            st.info(f"**{t(locale, 'talk_track')}**: Je standardise les incidents/CAPA, je détecte les récurrences, et je fournis un reporting traçable (audit-ready).")

    # --- Data ---
    with tabs[1]:
        st.markdown(f"### {t(locale, 'data_generate')}")
        c1, c2, c3 = st.columns([1,1,1])
        with c1:
            n = st.slider("N", 100, 2000, 500, 100, key=k("data", "n"))
        with c2:
            seed = st.number_input("seed", value=7, step=1, key=k("data", "seed"))
        with c3:
            if st.button(t(locale, "data_generate"), key=k("data", "gen")):
                st.session_state["df_raw"] = generate_mock_incidents(int(n), int(seed))
                st.session_state["data_source"] = "synthetic"
                st.rerun()

        st.markdown(f"### {t(locale, 'data_upload')}")
        up = st.file_uploader("CSV", type=["csv"], key=k("data", "upload"))
        if up is not None:
            df = pd.read_csv(up)
            st.session_state["df_raw"] = df
            st.session_state["data_source"] = "csv_upload"
            st.rerun()

        st.markdown(f"### {t(locale, 'download_template')}")
        tpl = make_template_csv()
        st.download_button(t(locale, "download_template"), data=tpl.to_csv(index=False).encode("utf-8"), file_name="remabec_incidents_template.csv", mime="text/csv", key=k("data", "tpl"))

        st.markdown("### Preview")
        st.dataframe(st.session_state.get("df_raw").head(25), use_container_width=True)

        st.markdown("### Data dictionary")
        specs = field_specs()
        st.dataframe(pd.DataFrame({"field": list(specs.keys()), "description": list(specs.values())}), use_container_width=True)

    # --- Quality ---
    with tabs[2]:
        summary, issues = run_quality_checks(df_std)
        st.markdown(f"#### {t(locale, 'dq_summary')}")
        st.dataframe(summary, use_container_width=True)
        st.markdown(f"#### {t(locale, 'dq_issues')}")
        st.dataframe(issues if not issues.empty else pd.DataFrame({"ok": ["No issues detected"]}), use_container_width=True)

    # --- Dashboard ---
    with tabs[3]:
        st.markdown("#### Incidents by hazard")
        h = df_scored.groupby(["hazard_type", "severity"]).size().reset_index(name="count")
        chart = alt.Chart(h).mark_bar().encode(
            x=alt.X("hazard_type:N", sort="-y"),
            y="count:Q",
            color="severity:N",
            tooltip=["hazard_type", "severity", "count"],
        )
        st.altair_chart(chart, use_container_width=True)

        st.markdown("#### CAPA overdue by site")
        if "capa_overdue" in df_scored.columns:
            s = df_scored[df_scored["capa_overdue"]].groupby("site").size().reset_index(name="overdue")
            st.altair_chart(alt.Chart(s).mark_bar().encode(x="site:N", y="overdue:Q", tooltip=["site","overdue"]), use_container_width=True)

    # --- Triage ---
    with tabs[4]:
        st.markdown(f"### {t(locale, 'triage_filters')}")
        c1, c2 = st.columns([1,1])
        with c1:
            min_score = st.slider(t(locale, "triage_min_score"), 0, 100, 50, 5, key=k("triage", "min_score"))
        with c2:
            top_n = st.slider(t(locale, "triage_topn"), 10, 300, 60, 10, key=k("triage", "top_n"))

        df_f = df_scored[pd.to_numeric(df_scored["risk_score"], errors="coerce").fillna(0) >= min_score]
        al = make_action_list(df_f, int(top_n))
        st.dataframe(_localize_display(al, locale), use_container_width=True, height=460)

        cA, cB = st.columns([1,1])
        with cA:
            st.download_button(t(locale, "triage_download_csv"), data=dataframe_to_csv_bytes(_localize_display(al, locale)), file_name="remabec_prioritized_incidents.csv", mime="text/csv", key=k("triage", "csv"))
        with cB:
            audit = build_audit_trail(
                dataset_source=st.session_state.get("data_source", "unknown"),
                n_rows=len(df_scored),
                columns=list(df_scored.columns),
                scoring_version=SCORING_VERSION,
                params={"min_score": int(min_score), "top_n": int(top_n)},
            )
            st.download_button(t(locale, "triage_download_audit"), data=audit_trail_to_bytes(audit), file_name="remabec_audit_trail.json", mime="application/json", key=k("triage", "audit"))


if __name__ == "__main__":
    main()
