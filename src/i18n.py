# -*- coding: utf-8 -*-
from __future__ import annotations

DEFAULT_LOCALE = "fr_qc"

LOCALE_LABELS = {"fr_qc": "FR‑QC", "fr": "FR", "en": "EN"}

STRINGS = {
    "fr_qc": {
        "app_title": "Groupe Rémabec — H&S / Incidents & CAPA (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité & contrôles",
            "3) Tableau de bord",
            "4) Triage & CAPA",
        ],
        "kpi_title": "Aperçu exécutif",
        "data_generate": "Générer données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le gabarit CSV",
        "dq_summary": "Résumé",
        "dq_issues": "Anomalies détectées",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "triage_download_csv": "Télécharger — liste priorisée (CSV)",
        "triage_download_audit": "Télécharger — audit trail (JSON)",
        "disclaimer": "Démo sur données synthétiques. Le score est un outil d'aide à la décision et doit être calibré avec vos politiques H&S.",
        "talk_track": "Ce que tu peux dire",
    },
    "fr": {
        "app_title": "Groupe Rémabec — Santé-sécurité / Incidents et CAPA (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité et contrôles",
            "3) Tableau de bord",
            "4) Triage et CAPA",
        ],
        "kpi_title": "Aperçu exécutif",
        "data_generate": "Générer des données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le modèle CSV",
        "dq_summary": "Résumé",
        "dq_issues": "Anomalies détectées",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "triage_download_csv": "Télécharger — liste priorisée (CSV)",
        "triage_download_audit": "Télécharger — audit trail (JSON)",
        "disclaimer": "Démo sur données synthétiques. Le score est un outil d'aide à la décision et doit être calibré avec vos politiques H&S.",
        "talk_track": "Ce que vous pouvez dire",
    },
    "en": {
        "app_title": "Groupe Rémabec — H&S / Incidents & CAPA (MVP)",
        "sidebar_language": "Language",
        "sidebar_mode": "Presenter mode (interview)",
        "tabs": [
            "0) Home — interview demo",
            "1) Data",
            "2) Data quality & controls",
            "3) Dashboard",
            "4) Triage & CAPA",
        ],
        "kpi_title": "Executive snapshot",
        "data_generate": "Generate synthetic data",
        "data_upload": "Upload a CSV",
        "download_template": "Download CSV template",
        "dq_summary": "Summary",
        "dq_issues": "Detected issues",
        "download_briefing": "Download — Briefing note (PDF)",
        "download_pack": "Download — Pack (ZIP)",
        "triage_filters": "Filters",
        "triage_topn": "Top N",
        "triage_min_score": "Minimum score",
        "triage_download_csv": "Download — prioritized list (CSV)",
        "triage_download_audit": "Download — audit trail (JSON)",
        "disclaimer": "Demo uses synthetic data. The score is decision support and must be calibrated with your H&S policy and historical records.",
        "talk_track": "Talk track",
    },
}


def t(locale: str, key: str):
    loc = locale if locale in STRINGS else DEFAULT_LOCALE
    return STRINGS.get(loc, {}).get(key) or STRINGS["en"].get(key) or key


def localize_tier(value: str, locale: str) -> str:
    if locale == "en":
        return {"Faible": "Low", "Moyen": "Medium", "Élevé": "High", "Critique": "Critical"}.get(value, value)
    return value


def localize_action(value: str, locale: str) -> str:
    mapping = {
        "fr_qc": {
            "containment": "Confinement immédiat / sécuriser la zone",
            "capa_due": "Accélérer CAPA (échéance)",
            "toolbox": "Toolbox talk / rappel",
            "procedure_review": "Revoir procédure / formation",
            "maintenance": "Action maintenance / guarding",
            "monitor": "Surveiller",
        },
        "fr": {
            "containment": "Confinement immédiat / sécuriser la zone",
            "capa_due": "Accélérer la CAPA (échéance)",
            "toolbox": "Toolbox talk / rappel",
            "procedure_review": "Revoir la procédure / formation",
            "maintenance": "Action maintenance / protection",
            "monitor": "Surveiller",
        },
        "en": {
            "containment": "Immediate containment / secure area",
            "capa_due": "Expedite CAPA (due)",
            "toolbox": "Toolbox talk / reminder",
            "procedure_review": "Procedure / training review",
            "maintenance": "Maintenance / guarding action",
            "monitor": "Monitor",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return mapping[loc].get(value, value)


def localize_reason_codes(value: str, locale: str) -> str:
    if not value or value == "—":
        return "—"
    codes = [c.strip() for c in str(value).split(";") if c.strip()]
    mapping = {
        "fr_qc": {
            "SEVERE": "Gravité élevée",
            "CAPA_OVERDUE": "CAPA en retard",
            "REPEAT_HAZARD_30D": "Récurrence (30 jours)",
            "MISSING_CAUSE": "Cause manquante",
        },
        "fr": {
            "SEVERE": "Gravité élevée",
            "CAPA_OVERDUE": "CAPA en retard",
            "REPEAT_HAZARD_30D": "Récurrence (30 jours)",
            "MISSING_CAUSE": "Cause manquante",
        },
        "en": {
            "SEVERE": "High severity",
            "CAPA_OVERDUE": "CAPA overdue",
            "REPEAT_HAZARD_30D": "Repeat (30 days)",
            "MISSING_CAUSE": "Missing root cause",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return "; ".join([mapping[loc].get(c, c) for c in codes])
