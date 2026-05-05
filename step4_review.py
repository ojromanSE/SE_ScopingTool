"""
Step 4 — Review & Generate SOW
Full summary, fee schedule preview, generate + download .docx.
"""

import streamlit as st
import pandas as pd
from docx_gen import generate_sow_docx
from constants import TEAM_MEMBERS


def _get(key, default=None):
    return st.session_state.get(key, default)


def _compute_fee(tasks: list, rates: dict, team: list, lumpsum_override: float) -> float:
    total = 0.0
    for task in tasks:
        for role, hrs in task["hours"].items():
            if role in team:
                total += hrs * rates.get(role, 0.0)
    return lumpsum_override if lumpsum_override > 0 else total


def render() -> None:
    st.subheader("Step 4 — Review & Generate SOW")

    team = _get("wiz_team_members", list(TEAM_MEMBERS.keys())[:2])
    tasks = _get("wiz_tasks", [])
    rates = _get("wiz_rates", {})
    fee_structure = _get("wiz_fee_structure", "lump_tm")
    lumpsum_override = _get("wiz_lumpsum_override", 0.0)
    tm_rate = _get("wiz_tm_rate", 0.0)
    deliverables = _get("wiz_deliverables", [])

    # ── Project Summary ───────────────────────────────────────────────
    st.markdown("#### Project Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Client", _get("wiz_client_name", "—"))
    col2.metric("Project Type", _get("wiz_project_type", "—"))
    col3.metric("Basin", _get("wiz_basin", "—"))

    col4, col5, col6 = st.columns(3)
    col4.metric("Wells", _get("wiz_well_count", "—"))
    col5.metric("Timeline", f"{_get('wiz_timeline_weeks', '—')} weeks")
    col6.metric("Complexity Tier", _get("wiz_complexity_tier", "—"))

    # ── Task Summary ──────────────────────────────────────────────────
    st.markdown("#### Task 1 — Scope of Services")
    if tasks:
        rows = []
        total_by_role: dict[str, float] = {}
        for task in tasks:
            row = {"Task": task["name"], "Description": task.get("description", "")}
            task_total_hrs = 0.0
            for role in team:
                hrs = task["hours"].get(role, 0.0)
                row[role] = hrs
                total_by_role[role] = total_by_role.get(role, 0.0) + hrs
                task_total_hrs += hrs
            row["Total Hrs"] = task_total_hrs
            rows.append(row)

        # Totals row
        totals_row = {"Task": "**TOTAL**", "Description": ""}
        grand_total = 0.0
        for role in team:
            totals_row[role] = total_by_role.get(role, 0.0)
            grand_total += total_by_role.get(role, 0.0)
        totals_row["Total Hrs"] = grand_total
        rows.append(totals_row)

        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.warning("No tasks defined. Go back to Step 3 to add tasks.")

    # ── Deliverables ──────────────────────────────────────────────────
    st.markdown("#### Deliverables")
    for d in deliverables:
        st.markdown(f"- {d}")

    # ── Fee Schedule ──────────────────────────────────────────────────
    st.markdown("#### Fee Schedule")
    fee_labels = {
        "lump_tm": "Lump Sum (Task 1) + T&M Supplemental (Task 2)",
        "lump": "Pure Lump Sum",
        "tm": "Pure Time & Materials",
    }
    st.caption(f"Structure: {fee_labels.get(fee_structure, fee_structure)}")

    lump_fee = _compute_fee(tasks, rates, team, lumpsum_override)

    if fee_structure in ("lump_tm", "lump"):
        fee_rows = []
        for role in team:
            hrs = total_by_role.get(role, 0.0) if tasks else 0.0
            rate = rates.get(role, 0.0)
            fee_rows.append({
                "Role": role,
                "Title": TEAM_MEMBERS.get(role, {}).get("title", ""),
                "Hours": hrs,
                "Rate ($/hr)": f"${rate:,.0f}",
                "Amount": f"${hrs * rate:,.0f}",
            })
        fee_rows.append({
            "Role": "**Task 1 Total**",
            "Title": "",
            "Hours": "",
            "Rate ($/hr)": "",
            "Amount": f"**${lump_fee:,.0f}**",
        })
        if fee_structure == "lump_tm":
            fee_rows.append({
                "Role": "Task 2 — Additional Services",
                "Title": "T&M supplemental",
                "Hours": "As needed",
                "Rate ($/hr)": f"${tm_rate:,.0f}",
                "Amount": "Per actual hours",
            })
        st.dataframe(pd.DataFrame(fee_rows), use_container_width=True, hide_index=True)
        st.metric("Task 1 Lump Sum", f"${lump_fee:,.0f}")

    elif fee_structure == "tm":
        st.info(f"Time & Materials at ${tm_rate:,.0f}/hr blended rate.")

    # ── Generate SOW ─────────────────────────────────────────────────
    st.divider()
    st.markdown("#### Generate Statement of Work")

    if st.button("Generate SOW (.docx)", type="primary"):
        if not _get("wiz_client_name"):
            st.error("Client name is missing. Go back to Step 1.")
            return
        if not tasks:
            st.error("No tasks defined. Go back to Step 3.")
            return

        with st.spinner("Generating SOW document..."):
            try:
                docx_bytes = generate_sow_docx(st.session_state)
                st.download_button(
                    label="Download SOW (.docx)",
                    data=docx_bytes,
                    file_name=f"ECA_SOW_{_get('wiz_client_name','Client').replace(' ','_')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
                st.success("SOW generated successfully.")
            except Exception as exc:
                st.error(f"Document generation failed: {exc}")
                raise

    st.divider()
    if st.button("← Back to Step 3"):
        st.session_state.wiz_step = 3
        st.rerun()
