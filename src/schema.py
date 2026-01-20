# -*- coding: utf-8 -*-
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = [
    "incident_id",
    "incident_date",
    "site",
    "hazard_type",
    "severity",
    "root_cause",
    "capa_status",
    "capa_due_date",
]

SYNONYMS = {
    "date": "incident_date",
    "incident": "incident_id",
    "hazard": "hazard_type",
    "severity_level": "severity",
    "cause": "root_cause",
    "due_date": "capa_due_date",
    "status": "capa_status",
}


def required_columns():
    return list(REQUIRED_COLUMNS)


def field_specs():
    return {
        "incident_id": "Identifiant incident",
        "incident_date": "Date (YYYY-MM-DD)",
        "site": "Site",
        "hazard_type": "Type de danger",
        "severity": "Gravité (Near miss / First aid / Medical / Lost time)",
        "root_cause": "Cause racine",
        "capa_status": "Statut CAPA (Open/In progress/Closed)",
        "capa_due_date": "Échéance CAPA (YYYY-MM-DD)",
        "area": "Zone (optionnel)",
        "action_owner": "Responsable (optionnel)",
        "notes": "Notes (optionnel)",
    }


def standardize_columns(df: pd.DataFrame):
    out = df.copy()
    rename_map = {}
    for c in list(out.columns):
        key = str(c).strip().lower()
        if key in SYNONYMS:
            rename_map[c] = SYNONYMS[key]
    if rename_map:
        out = out.rename(columns=rename_map)
    return out, rename_map
