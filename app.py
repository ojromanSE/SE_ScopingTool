"""
ECA SOW Generator — Entry point.
Header, step progress bar, and wizard routing via wiz_step session state.
"""

import streamlit as st

st.set_page_config(
    page_title="ECA SOW Generator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Session state defaults ────────────────────────────────────────────
if "wiz_step" not in st.session_state:
    st.session_state.wiz_step = 0

# ── Header ────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 5])
with col_logo:
    st.markdown(
        "<div style='font-size:2.4em;font-weight:900;color:#1E3A5F;letter-spacing:-1px;'>ECA</div>",
        unsafe_allow_html=True,
    )
with col_title:
    st.markdown(
        "<h2 style='margin-top:8px;color:#1E3A5F;'>Statement of Work Generator</h2>",
        unsafe_allow_html=True,
    )
    st.caption("Energy Capital Advisors / Schaper Energy LLC")

st.divider()

# ── Step progress bar ─────────────────────────────────────────────────
STEPS = [
    "0 · Parse",
    "1 · Intake",
    "2 · Complexity",
    "3 · Tasks",
    "4 · Review",
]

current_step = st.session_state.wiz_step
progress_cols = st.columns(len(STEPS))
for i, (col, label) in enumerate(zip(progress_cols, STEPS)):
    with col:
        if i < current_step:
            st.markdown(
                f"<div style='text-align:center;color:#1E3A5F;font-weight:600;'>✓ {label}</div>",
                unsafe_allow_html=True,
            )
        elif i == current_step:
            st.markdown(
                f"<div style='text-align:center;background:#1E3A5F;color:white;"
                f"padding:4px 8px;border-radius:4px;font-weight:600;'>{label}</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"<div style='text-align:center;color:#aaa;'>{label}</div>",
                unsafe_allow_html=True,
            )

st.divider()

# ── Step router ───────────────────────────────────────────────────────
if current_step == 0:
    import step0_parser
    step0_parser.render()
elif current_step == 1:
    import step1_intake
    step1_intake.render()
elif current_step == 2:
    import step2_complexity
    step2_complexity.render()
elif current_step == 3:
    import step3_tasks
    step3_tasks.render()
elif current_step == 4:
    import step4_review
    step4_review.render()
else:
    st.error(f"Unknown step: {current_step}")
    st.session_state.wiz_step = 0
    st.rerun()
