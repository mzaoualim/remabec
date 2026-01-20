# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import timedelta
import pandas as pd
import numpy as np


SEV_POINTS = {
    "Near miss": 10,
    "First aid": 25,
    "Medical": 45,
    "Lost time": 65,
}


def score_incidents(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    # Normalize dates
    out["incident_date"] = pd.to_datetime(out.get("incident_date"), errors="coerce")
    out["capa_due_date"] = pd.to_datetime(out.get("capa_due_date"), errors="coerce")

    # CAPA overdue
    today = pd.Timestamp.today().normalize()
    out["capa_overdue"] = out["capa_due_date"].notna() & (out["capa_due_date"] < today) & out.get("capa_status", "").astype(str).isin(["Open", "In progress"])

    # Repeat hazard on same site over last 30 days
    out["repeat_hazard_30d"] = False
    if len(out) > 0 and "site" in out.columns and "hazard_type" in out.columns:
        for (site, hazard), g in out.sort_values("incident_date").groupby(["site", "hazard_type"], dropna=False):
            dates = g["incident_date"]
            # mark any incident that has another within previous 30 days
            idx = g.index
            for i, d in zip(idx, dates):
                if pd.isna(d):
                    continue
                window_start = d - pd.Timedelta(days=30)
                if ((dates < d) & (dates >= window_start)).any():
                    out.loc[i, "repeat_hazard_30d"] = True

    risk_scores = []
    tiers = []
    actions = []
    reasons_all = []

    for _, r in out.iterrows():
        reasons = []
        score = 0

        sev = str(r.get("severity", "Near miss"))
        sev_points = SEV_POINTS.get(sev, 10)
        score += sev_points
        if sev_points >= 45:
            reasons.append("SEVERE")

        if bool(r.get("capa_overdue", False)):
            score += 25
            reasons.append("CAPA_OVERDUE")

        if bool(r.get("repeat_hazard_30d", False)):
            score += 15
            reasons.append("REPEAT_HAZARD_30D")

        if not str(r.get("root_cause", "")).strip():
            score += 8
            reasons.append("MISSING_CAUSE")

        score = int(np.clip(score, 0, 100))

        if score < 25:
            tier = "Faible"
        elif score < 50:
            tier = "Moyen"
        elif score < 75:
            tier = "Élevé"
        else:
            tier = "Critique"

        # Recommended action (simple)
        if tier == "Critique":
            action = "containment"
        elif bool(r.get("capa_overdue", False)):
            action = "capa_due"
        elif bool(r.get("repeat_hazard_30d", False)):
            action = "procedure_review"
        elif sev in ["First aid", "Medical"]:
            action = "toolbox"
        else:
            action = "monitor"

        risk_scores.append(score)
        tiers.append(tier)
        actions.append(action)
        reasons_all.append(";".join(reasons) if reasons else "—")

    out["risk_score"] = risk_scores
    out["risk_tier"] = tiers
    out["recommended_action"] = actions
    out["reason_codes"] = reasons_all

    return out


def make_action_list(df_scored: pd.DataFrame, top_n: int = 60) -> pd.DataFrame:
    cols = [
        "incident_id",
        "incident_date",
        "site",
        "area",
        "hazard_type",
        "severity",
        "root_cause",
        "capa_status",
        "capa_due_date",
        "capa_overdue",
        "repeat_hazard_30d",
        "risk_score",
        "risk_tier",
        "recommended_action",
        "reason_codes",
    ]
    existing = [c for c in cols if c in df_scored.columns]

    df_sorted = df_scored.sort_values(by=["risk_score", "capa_overdue"], ascending=[False, False], kind="mergesort")
    return df_sorted[existing].head(top_n).reset_index(drop=True)
