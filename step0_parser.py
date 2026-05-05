"""
Step 0 — Project Parser
Two tabs: AI text paste | ARIES file upload
Populates wiz_ session state keys for downstream steps.
"""

import streamlit as st
from ai_parser import parse_project_text
from aries_scanner import scan_ac_property, scan_ac_economic, pre_score_complexity
from constants import PROJECT_TYPES, BASINS


def _apply_parsed(parsed: dict, complexity_scores: dict | None = None) -> None:
    """Write parsed fields into session state (non-destructive — only sets if value present)."""
    mapping = {
        "client_name": "wiz_client_name",
        "client_contact": "wiz_client_contact",
        "project_type": "wiz_project_type",
        "basin": "wiz_basin",
        "well_count": "wiz_well_count",
        "rescat_count": "wiz_rescat_count",
        "timeline_weeks": "wiz_timeline_weeks",
        "notes": "wiz_notes",
    }
    for src, dst in mapping.items():
        val = parsed.get(src)
        if val is not None:
            # Coerce project_type / basin to closest list item
            if src == "project_type":
                val = _closest(val, PROJECT_TYPES)
            elif src == "basin":
                val = _closest(val, BASINS)
            st.session_state[dst] = val

    scores = complexity_scores or parsed.get("complexity_scores") or {}
    for dim, score in scores.items():
        if score is not None:
            st.session_state[f"wiz_complexity_{dim}"] = int(score)


def _closest(value: str, options: list[str]) -> str:
    value_lower = value.lower()
    for opt in options:
        if value_lower in opt.lower() or opt.lower() in value_lower:
            return opt
    return options[-1]  # fallback to "Other"


def render() -> None:
    st.subheader("Step 0 — Project Parser")
    st.caption("Pre-fill the intake form using AI text parsing or ARIES file upload. You can skip and fill everything manually.")

    tab_ai, tab_aries = st.tabs(["AI Text Parser", "ARIES File Upload"])

    # ── AI Text Parser ──────────────────────────────────────────────
    with tab_ai:
        st.markdown("Paste any project description, email, RFP excerpt, or notes. Claude will extract key fields.")
        raw_text = st.text_area(
            "Project description",
            height=220,
            placeholder="e.g. 'Client: Detring Energy Advisors. PDP evaluation of 47 Eagle Ford wells for borrowing base renewal. Need reserves cert and ARIES file by end of May. WI varies 12.5–75%.'",
            key="wiz_ai_raw_text",
        )
        if st.button("Parse with AI", type="primary", disabled=not raw_text.strip()):
            with st.spinner("Calling Claude..."):
                try:
                    parsed = parse_project_text(raw_text)
                    _apply_parsed(parsed)
                    st.success("Fields extracted — review and edit in Step 1.")
                    with st.expander("Raw JSON response"):
                        st.json(parsed)
                except Exception as exc:
                    st.error(f"AI parsing failed: {exc}")

    # ── ARIES File Upload ────────────────────────────────────────────
    with tab_aries:
        st.markdown("Upload ARIES CSV/Excel exports to automatically score complexity dimensions.")
        col1, col2 = st.columns(2)
        with col1:
            prop_file = st.file_uploader(
                "AC_PROPERTY export (CSV or Excel)",
                type=["csv", "xlsx", "xls"],
                key="wiz_prop_file",
            )
        with col2:
            econ_file = st.file_uploader(
                "AC_ECONOMIC export — optional (CSV or Excel)",
                type=["csv", "xlsx", "xls"],
                key="wiz_econ_file",
            )

        if st.button("Scan ARIES Files", disabled=prop_file is None):
            with st.spinner("Scanning files..."):
                try:
                    prop_metrics = scan_ac_property(prop_file)
                    econ_metrics = scan_ac_economic(econ_file) if econ_file else None
                    scores = pre_score_complexity(prop_metrics, econ_metrics)
                    _apply_parsed(
                        {
                            "well_count": prop_metrics["well_count"],
                            "rescat_count": prop_metrics["rescat_count"],
                        },
                        complexity_scores=scores,
                    )
                    st.success(f"Scanned {prop_metrics['well_count']} wells across {prop_metrics['rescat_count']} ResCat(s).")
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.metric("Wells", prop_metrics["well_count"])
                        st.metric("ResCats", prop_metrics["rescat_count"])
                        st.metric("WI Std Dev", f"{prop_metrics['wi_std']:.3f}")
                    with col_b:
                        if econ_metrics:
                            st.metric("Keyword Families", len(econ_metrics["keyword_families_found"]))
                            st.write("Families:", ", ".join(econ_metrics["keyword_families_found"]))
                    st.write("**Pre-scored complexity dimensions:**")
                    st.json(scores)
                except Exception as exc:
                    st.error(f"ARIES scan failed: {exc}")

    # ── Navigation ──────────────────────────────────────────────────
    st.divider()
    if st.button("Continue to Step 1 →", type="primary"):
        st.session_state.wiz_step = 1
        st.rerun()
