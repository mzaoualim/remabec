# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date, timedelta
import numpy as np
import pandas as pd


def make_template_csv() -> pd.DataFrame:
    cols = [
        "incident_id",
        "incident_date",
        "site",
        "hazard_type",
        "severity",
        "root_cause",
        "capa_status",
        "capa_due_date",
        "area",
        "action_owner",
        "notes",
    ]
    return pd.DataFrame({c: [] for c in cols})


def generate_mock_incidents(n: int = 500, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    sites = ["La Tuque", "Parent", "Rivière-aux-Rats", "Shawinigan"]
    hazards = ["Chute d'objet", "Machine guarding", "Véhicule", "Glissade", "Manutention", "Énergie (LOTO)"]
    severities = ["Near miss", "First aid", "Medical", "Lost time"]
    causes = ["Procédure", "Formation", "Équipement", "Environnement", "Facteurs humains", "Supervision"]
    statuses = ["Open", "In progress", "Closed"]

    today = date.today()
    dates = [today - timedelta(days=int(rng.integers(0, 120))) for _ in range(n)]

    df = pd.DataFrame({
        "incident_id": [f"INC-{100000+i}" for i in range(n)],
        "incident_date": dates,
        "site": rng.choice(sites, size=n),
        "hazard_type": rng.choice(hazards, size=n, p=[0.18,0.18,0.14,0.14,0.18,0.18]),
        "severity": rng.choice(severities, size=n, p=[0.55,0.25,0.15,0.05]),
        "root_cause": rng.choice(causes, size=n),
        "capa_status": rng.choice(statuses, size=n, p=[0.25,0.25,0.50]),
        "area": rng.choice(["Yard", "Scierie", "Maintenance", "Expédition", "—"], size=n, p=[0.25,0.30,0.20,0.20,0.05]),
        "action_owner": rng.choice(["HSE", "Superviseur", "Maintenance", "RH", "Qualité"], size=n, p=[0.30,0.30,0.20,0.10,0.10]),
        "notes": ["" for _ in range(n)],
    })

    # Due dates: only for non-closed in most cases
    due = []
    for d, status in zip(df["incident_date"], df["capa_status"]):
        if status == "Closed" and rng.random() < 0.7:
            due.append(pd.NaT)
        else:
            due.append(d + timedelta(days=int(rng.integers(7, 45))))
    df["capa_due_date"] = due

    # Create some missing cause for data quality demo
    mask_missing = rng.random(n) < 0.04
    df.loc[mask_missing, "root_cause"] = ""

    return df
