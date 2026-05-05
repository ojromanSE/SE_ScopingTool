"""
Reads AC_PROPERTY + AC_ECONOMIC CSV/Excel exports from ARIES.
Extracts well count, ResCats, WI/NRI variance, sidefile keyword families,
and pre-scores all 6 complexity dimensions.
"""

import io
import pandas as pd
import numpy as np
from constants import KEYWORD_FAMILIES


def _read_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    data = uploaded_file.read()
    uploaded_file.seek(0)
    if name.endswith(".csv"):
        return pd.read_csv(io.BytesIO(data), low_memory=False)
    return pd.read_excel(io.BytesIO(data))


def _normalize_cols(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [c.strip().upper().replace(" ", "_") for c in df.columns]
    return df


def scan_ac_property(uploaded_file) -> dict:
    """Extract well-level metrics from AC_PROPERTY table."""
    df = _normalize_cols(_read_file(uploaded_file))

    # Identify well identifier column
    id_col = next((c for c in df.columns if "PROPNUM" in c or "PROP_NUM" in c or "WELL_ID" in c), df.columns[0])

    well_count = df[id_col].nunique()

    # ResCat column variants
    rescat_col = next((c for c in df.columns if "RESCAT" in c or "RES_CAT" in c or "CATEGORY" in c), None)
    rescat_count = df[rescat_col].nunique() if rescat_col else 1

    # WI / NRI columns
    wi_col = next((c for c in df.columns if c in ("WI", "WORKING_INTEREST", "WORK_INT")), None)
    nri_col = next((c for c in df.columns if c in ("NRI", "NET_REVENUE_INT", "NET_REV_INT")), None)

    wi_std = float(df[wi_col].std()) if wi_col and df[wi_col].dtype != object else 0.0
    nri_std = float(df[nri_col].std()) if nri_col and df[nri_col].dtype != object else 0.0
    ownership_variance = max(wi_std, nri_std)

    return {
        "well_count": well_count,
        "rescat_count": rescat_count,
        "wi_std": wi_std,
        "nri_std": nri_std,
        "ownership_variance": ownership_variance,
        "columns_found": list(df.columns),
    }


def scan_ac_economic(uploaded_file) -> dict:
    """Extract sidefile keyword family diversity from AC_ECONOMIC table."""
    df = _normalize_cols(_read_file(uploaded_file))

    # Keyword column
    kw_col = next((c for c in df.columns if "KEYWORD" in c or "KEY" == c or "SIDEFILE" in c), df.columns[0])
    keywords_present = set(df[kw_col].dropna().str.upper().unique())

    family_hits: dict[str, list[str]] = {}
    for family, members in KEYWORD_FAMILIES.items():
        matched = [k for k in members if any(k in kw for kw in keywords_present)]
        if matched:
            family_hits[family] = matched

    return {
        "keyword_families_found": list(family_hits.keys()),
        "family_detail": family_hits,
        "unique_keywords": len(keywords_present),
    }


def pre_score_complexity(prop_metrics: dict, econ_metrics: dict | None = None) -> dict:
    """
    Derive initial complexity scores (1–5) for all 6 dimensions
    based on ARIES scan results.
    """
    scores = {}

    # --- source ---
    # We have a clean ARIES export if we got here; default 1–2
    scores["source"] = 1 if prop_metrics.get("well_count", 0) > 0 else 2

    # --- scale ---
    wells = prop_metrics.get("well_count", 0)
    rescats = prop_metrics.get("rescat_count", 1)
    scale_index = wells * rescats
    if scale_index < 25:
        scores["scale"] = 1
    elif scale_index < 100:
        scores["scale"] = 2
    elif scale_index < 300:
        scores["scale"] = 3
    elif scale_index < 1000:
        scores["scale"] = 4
    else:
        scores["scale"] = 5

    # --- ownership ---
    var = prop_metrics.get("ownership_variance", 0.0)
    if var < 0.01:
        scores["ownership"] = 1
    elif var < 0.05:
        scores["ownership"] = 2
    elif var < 0.10:
        scores["ownership"] = 3
    elif var < 0.20:
        scores["ownership"] = 4
    else:
        scores["ownership"] = 5

    # --- sidefile ---
    if econ_metrics:
        n_families = len(econ_metrics.get("keyword_families_found", []))
        families = econ_metrics.get("keyword_families_found", [])
        if n_families <= 2 and "hedging" not in families and "advanced" not in families:
            scores["sidefile"] = 1 if n_families <= 1 else 2
        elif n_families <= 4:
            scores["sidefile"] = 3
        elif "advanced" not in families:
            scores["sidefile"] = 4
        else:
            scores["sidefile"] = 5
    else:
        scores["sidefile"] = 2  # default without econ file

    # forecast and deliverable default to middle — user adjusts in Step 2
    scores["forecast"] = 2
    scores["deliverable"] = 2

    return scores
