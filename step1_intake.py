"""
Step 1 — Project Intake Form
Pre-filled from Step 0; fully editable by the user.
"""

import datetime
import streamlit as st
from constants import PROJECT_TYPES, BASINS, TEAM_MEMBERS


def _get(key: str, default=None):
    return st.session_state.get(key, default)


def render() -> None:
    st.subheader("Step 1 — Project Intake")

    with st.form("intake_form"):
        st.markdown("#### Client & Project")
        col1, col2 = st.columns(2)
        with col1:
            client_name = st.text_input("Client Name *", value=_get("wiz_client_name", ""))
            client_contact = st.text_input("Client Contact / Email", value=_get("wiz_client_contact", ""))
            client_address1 = st.text_input("Address Line 1", value=_get("wiz_client_address1", ""))
            client_address2 = st.text_input("Address Line 2 (City, ST ZIP)", value=_get("wiz_client_address2", ""))
        with col2:
            project_type_idx = PROJECT_TYPES.index(_get("wiz_project_type", PROJECT_TYPES[0])) if _get("wiz_project_type") in PROJECT_TYPES else 0
            project_type = st.selectbox("Project Type *", PROJECT_TYPES, index=project_type_idx)

            basin_idx = BASINS.index(_get("wiz_basin", BASINS[0])) if _get("wiz_basin") in BASINS else 0
            basin = st.selectbox("Basin / Geography", BASINS, index=basin_idx)

            job_code = st.text_input("Job Code / Reference #", value=_get("wiz_job_code", ""))
            sow_date = st.date_input("SOW Date", value=_get("wiz_sow_date", datetime.date.today()))

        st.markdown("#### Scope")
        col3, col4 = st.columns(2)
        with col3:
            well_count = st.number_input("Estimated Well Count", min_value=0, value=int(_get("wiz_well_count", 0) or 0), step=1)
            rescat_count = st.number_input("Reserves Categories", min_value=1, max_value=6, value=int(_get("wiz_rescat_count", 1) or 1), step=1)
        with col4:
            timeline_weeks = st.number_input("Target Timeline (weeks)", min_value=1, value=int(_get("wiz_timeline_weeks", 4) or 4), step=1)
            revised = st.checkbox("This is a Revised SOW", value=_get("wiz_revised", False))

        notes = st.text_area("Project Notes / Background", value=_get("wiz_notes", ""), height=120)

        st.markdown("#### Project Team")
        team_options = list(TEAM_MEMBERS.keys())
        selected_team = st.multiselect(
            "Team Members",
            team_options,
            default=_get("wiz_team_members", team_options[:2]),
        )

        submitted = st.form_submit_button("Save & Continue →", type="primary")

    if submitted:
        if not client_name.strip():
            st.error("Client Name is required.")
            return

        st.session_state.update(
            {
                "wiz_client_name": client_name.strip(),
                "wiz_client_contact": client_contact.strip(),
                "wiz_client_address1": client_address1.strip(),
                "wiz_client_address2": client_address2.strip(),
                "wiz_project_type": project_type,
                "wiz_basin": basin,
                "wiz_job_code": job_code.strip(),
                "wiz_sow_date": sow_date,
                "wiz_well_count": well_count,
                "wiz_rescat_count": rescat_count,
                "wiz_timeline_weeks": timeline_weeks,
                "wiz_revised": revised,
                "wiz_notes": notes.strip(),
                "wiz_team_members": selected_team,
            }
        )
        st.session_state.wiz_step = 2
        st.rerun()

    st.divider()
    if st.button("← Back to Step 0"):
        st.session_state.wiz_step = 0
        st.rerun()
