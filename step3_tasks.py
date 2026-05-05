"""
Step 3 — Task Builder & Fee Structure
Per-role rate table, task builder, fee structure selector.
"""

import streamlit as st
import pandas as pd
from constants import TASK_TEMPLATES, TEAM_MEMBERS, COMPLEXITY_TIER_MULTIPLIERS, DELIVERABLES_MAP


def _default_rates() -> dict[str, float]:
    return {name: info["default_rate"] for name, info in TEAM_MEMBERS.items()}


def _compute_task_hours(template_hours: dict, multiplier: float, team: list[str]) -> dict[str, float]:
    return {
        role: round(hours * multiplier, 1)
        for role, hours in template_hours.items()
        if role in team
    }


def render() -> None:
    st.subheader("Step 3 — Tasks & Fee Structure")

    multiplier = st.session_state.get("wiz_complexity_multiplier", 1.0)
    tier = st.session_state.get("wiz_complexity_tier", 2)
    team = st.session_state.get("wiz_team_members", list(TEAM_MEMBERS.keys())[:2])
    project_type = st.session_state.get("wiz_project_type", "Other")

    st.caption(f"Complexity Tier {tier} · Hour multiplier {multiplier:.1f}×")

    # ── Rate Table ───────────────────────────────────────────────────
    st.markdown("#### Hourly Rates")
    saved_rates = st.session_state.get("wiz_rates", _default_rates())
    rates: dict[str, float] = {}
    rate_cols = st.columns(len(team))
    for i, member in enumerate(team):
        with rate_cols[i]:
            rates[member] = st.number_input(
                f"{member} ($/hr)",
                min_value=0.0,
                value=float(saved_rates.get(member, TEAM_MEMBERS[member]["default_rate"])),
                step=25.0,
                key=f"rate_{member}",
            )

    # ── Task Builder ─────────────────────────────────────────────────
    st.markdown("#### Task 1 — Scope of Services")
    st.caption("Add tasks from templates or enter custom tasks. Hours auto-scaled by complexity tier.")

    saved_tasks = st.session_state.get("wiz_tasks", [])

    # Template picker
    with st.expander("Add from template"):
        tmpl_col1, tmpl_col2 = st.columns([2, 1])
        with tmpl_col1:
            chosen_template = st.selectbox("Template", list(TASK_TEMPLATES.keys()), key="tmpl_select")
        with tmpl_col2:
            if st.button("Add Template Task"):
                tmpl = TASK_TEMPLATES[chosen_template]
                hours = _compute_task_hours(tmpl["base_hours"], multiplier, team)
                new_task = {
                    "name": chosen_template,
                    "description": tmpl["description"],
                    "hours": hours,
                }
                tasks_list = st.session_state.get("wiz_tasks", [])
                # Avoid duplicates by name
                if not any(t["name"] == chosen_template for t in tasks_list):
                    tasks_list.append(new_task)
                    st.session_state["wiz_tasks"] = tasks_list
                    st.rerun()

    # Custom task
    with st.expander("Add custom task"):
        custom_name = st.text_input("Task name", key="custom_task_name")
        custom_desc = st.text_input("Description", key="custom_task_desc")
        custom_hours: dict[str, float] = {}
        c_cols = st.columns(len(team))
        for i, member in enumerate(team):
            with c_cols[i]:
                custom_hours[member] = st.number_input(
                    f"{member} (hrs)", min_value=0.0, value=0.0, step=1.0, key=f"custom_hr_{member}"
                )
        if st.button("Add Custom Task") and custom_name.strip():
            tasks_list = st.session_state.get("wiz_tasks", [])
            tasks_list.append({
                "name": custom_name.strip(),
                "description": custom_desc.strip(),
                "hours": {m: h for m, h in custom_hours.items() if h > 0},
            })
            st.session_state["wiz_tasks"] = tasks_list
            st.rerun()

    # Display current tasks
    tasks_list = st.session_state.get("wiz_tasks", [])
    if tasks_list:
        st.markdown("**Current Tasks**")
        to_remove = None
        for idx, task in enumerate(tasks_list):
            with st.container():
                tc1, tc2 = st.columns([5, 1])
                with tc1:
                    st.markdown(f"**{idx+1}. {task['name']}**")
                    if task.get("description"):
                        st.caption(task["description"])
                    hrs_summary = " · ".join(f"{r}: {h}h" for r, h in task["hours"].items())
                    st.caption(hrs_summary)
                with tc2:
                    if st.button("Remove", key=f"rm_{idx}"):
                        to_remove = idx
        if to_remove is not None:
            tasks_list.pop(to_remove)
            st.session_state["wiz_tasks"] = tasks_list
            st.rerun()
    else:
        st.info("No tasks added yet. Use the expanders above to add tasks.")

    # ── Deliverables ─────────────────────────────────────────────────
    st.markdown("#### Deliverables")
    default_deliverables = DELIVERABLES_MAP.get(project_type, DELIVERABLES_MAP["Other"])
    saved_deliverables = st.session_state.get("wiz_deliverables", default_deliverables)
    deliverables_text = st.text_area(
        "Deliverables (one per line)",
        value="\n".join(saved_deliverables),
        height=120,
        key="deliverables_area",
    )

    # ── Fee Structure ─────────────────────────────────────────────────
    st.markdown("#### Fee Structure")
    fee_options = {
        "lump_tm": "Lump Sum (Task 1) + T&M Supplemental (Task 2)",
        "lump": "Pure Lump Sum",
        "tm": "Pure Time & Materials (T&M)",
    }
    saved_fee = st.session_state.get("wiz_fee_structure", "lump_tm")
    fee_structure = st.radio(
        "Fee type",
        options=list(fee_options.keys()),
        format_func=lambda k: fee_options[k],
        index=list(fee_options.keys()).index(saved_fee),
        horizontal=True,
    )

    lumpsum_override = 0.0
    tm_rate = 0.0

    if fee_structure in ("lump_tm", "lump"):
        lumpsum_override = st.number_input(
            "Lump Sum Override (leave 0 to auto-calculate from hours)",
            min_value=0.0,
            value=float(st.session_state.get("wiz_lumpsum_override", 0.0)),
            step=100.0,
        )
    if fee_structure in ("lump_tm", "tm"):
        tm_rate_default = rates.get(team[0], 225.0) if team else 225.0
        tm_rate = st.number_input(
            "T&M Blended Rate ($/hr) for supplemental work",
            min_value=0.0,
            value=float(st.session_state.get("wiz_tm_rate", tm_rate_default)),
            step=25.0,
        )

    # ── Fee Summary Preview ───────────────────────────────────────────
    if tasks_list:
        total_by_role: dict[str, float] = {}
        for task in tasks_list:
            for role, hrs in task["hours"].items():
                total_by_role[role] = total_by_role.get(role, 0.0) + hrs

        auto_lump = sum(total_by_role.get(r, 0) * rates.get(r, 0) for r in team)
        display_lump = lumpsum_override if lumpsum_override > 0 else auto_lump

        st.markdown("**Fee Preview**")
        preview_rows = []
        for role in team:
            hrs = total_by_role.get(role, 0.0)
            rate = rates.get(role, 0.0)
            preview_rows.append({"Role": role, "Hours": hrs, "Rate ($/hr)": rate, "Amount": hrs * rate})
        df_preview = pd.DataFrame(preview_rows)
        st.dataframe(df_preview, use_container_width=True, hide_index=True)
        st.metric("Calculated Lump Sum", f"${auto_lump:,.0f}")
        if lumpsum_override > 0:
            st.metric("Override Lump Sum", f"${lumpsum_override:,.0f}")

    st.divider()
    col_left, col_right = st.columns(2)
    with col_left:
        if st.button("← Back to Step 2"):
            st.session_state.wiz_step = 2
            st.rerun()
    with col_right:
        if st.button("Save & Continue →", type="primary"):
            deliverables_list = [d.strip() for d in deliverables_text.splitlines() if d.strip()]
            st.session_state.update(
                {
                    "wiz_rates": rates,
                    "wiz_fee_structure": fee_structure,
                    "wiz_lumpsum_override": lumpsum_override,
                    "wiz_tm_rate": tm_rate,
                    "wiz_deliverables": deliverables_list,
                }
            )
            st.session_state.wiz_step = 4
            st.rerun()
