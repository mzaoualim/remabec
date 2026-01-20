# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
from typing import List, Tuple

import pandas as pd

from .schema import required_columns


def run_quality_checks(df: pd.DataFrame, as_of: date | None = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    if as_of is None:
        as_of = date.today()

    issues: List[dict] = []
    n_rows = len(df)

    # Required columns
    for c in required_columns():
        if c not in df.columns:
            issues.append({"issue_type": f"Missing required column: {c}", "severity": "Critical", "count": n_rows, "examples": "—"})

    # Missing values
    for c in required_columns():
        if c in df.columns:
            cnt = int(df[c].isna().sum()) + int((df[c].astype(str).str.strip() == "").sum())
            if cnt > 0:
                issues.append({"issue_type": f"Missing values in {c}", "severity": "High", "count": cnt, "examples": "—"})

    # Duplicate incident_id
    if "incident_id" in df.columns:
        dup = df["incident_id"].duplicated(keep=False)
        if int(dup.sum()) > 0:
            ex = df.loc[dup, "incident_id"].head(5).tolist()
            issues.append({"issue_type": "Duplicate incident_id", "severity": "High", "count": int(dup.sum()), "examples": ", ".join(map(str, ex))})

    # Date coherence
    if "incident_date" in df.columns:
        d = pd.to_datetime(df["incident_date"], errors="coerce")
        future = d.dt.date > as_of
        if int(future.sum()) > 0:
            issues.append({"issue_type": "incident_date in the future", "severity": "Medium", "count": int(future.sum()), "examples": "—"})

    if "capa_due_date" in df.columns and "incident_date" in df.columns:
        due = pd.to_datetime(df["capa_due_date"], errors="coerce")
        inc = pd.to_datetime(df["incident_date"], errors="coerce")
        bad = (due.notna()) & (inc.notna()) & (due < inc)
        if int(bad.sum()) > 0:
            issues.append({"issue_type": "CAPA due date before incident date", "severity": "Medium", "count": int(bad.sum()), "examples": "—"})

    # Status validity
    if "capa_status" in df.columns:
        valid = {"Open", "In progress", "Closed"}
        bad = ~df["capa_status"].astype(str).isin(valid)
        if int(bad.sum()) > 0:
            issues.append({"issue_type": "Invalid capa_status", "severity": "Medium", "count": int(bad.sum()), "examples": "—"})

    summary = pd.DataFrame([
        {
            "rows": n_rows,
            "columns": len(df.columns),
            "completeness": round(1 - (sum(int(df[c].isna().sum()) for c in df.columns) / (max(1, n_rows*max(1,len(df.columns)) ))), 3),
        }
    ])

    issues_df = pd.DataFrame(issues)
    if not issues_df.empty:
        issues_df = issues_df.sort_values(by=["severity", "count"], ascending=[True, False])

    return summary, issues_df
