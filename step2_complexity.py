"""
Step 2 — ARIES Complexity Scoring
6-dimension scoring with rationale callouts and composite tier calculation.
"""

import streamlit as st
from constants import COMPLEXITY_DIMENSIONS, COMPLEXITY_TIER_MULTIPLIERS


def _weighted_tier(scores: dict) -> float:
    total = 0.0
    for dim_id, dim_cfg in COMPLEXITY_DIMENSIONS.items():
        score = scores.get(dim_id, 3)
        total += score * dim_cfg["weight"]
    return total


def _round_tier(raw: float) -> int:
    return max(1, min(5, round(raw)))


def render() -> None:
    st.subheader("Step 2 — Complexity Scoring")
    st.caption("Score each dimension 1–5. Scores pre-populated from ARIES scan or AI parser where available.")

    scores: dict[str, int] = {}

    for dim_id, dim_cfg in COMPLEXITY_DIMENSIONS.items():
        with st.expander(
            f"**{dim_cfg['label']}** — weight {int(dim_cfg['weight']*100)}%",
            expanded=True,
        ):
            current = st.session_state.get(f"wiz_complexity_{dim_id}", 2)
            col_score, col_desc = st.columns([1, 3])
            with col_score:
                score = st.radio(
                    "Score",
                    options=[1, 2, 3, 4, 5],
                    index=current - 1,
                    key=f"radio_{dim_id}",
                    horizontal=True,
                )
            with col_desc:
                st.info(f"**{score}** — {dim_cfg['options'][score]}")
                st.caption(dim_cfg["description"])
            scores[dim_id] = score

    raw_tier = _weighted_tier(scores)
    composite_tier = _round_tier(raw_tier)
    multiplier = COMPLEXITY_TIER_MULTIPLIERS[composite_tier]

    st.divider()
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Raw Weighted Score", f"{raw_tier:.2f}")
    col_b.metric("Composite Tier", composite_tier)
    col_c.metric("Hour Multiplier", f"{multiplier:.1f}×")

    tier_labels = {1: "Minimal", 2: "Standard", 3: "Elevated", 4: "Complex", 5: "Highly Complex"}
    st.success(f"**Tier {composite_tier} — {tier_labels[composite_tier]}**: All base task hours will be multiplied by {multiplier:.1f}×")

    st.divider()
    col_left, col_right = st.columns(2)
    with col_left:
        if st.button("← Back to Step 1"):
            st.session_state.wiz_step = 1
            st.rerun()
    with col_right:
        if st.button("Save & Continue →", type="primary"):
            for dim_id, score in scores.items():
                st.session_state[f"wiz_complexity_{dim_id}"] = score
            st.session_state["wiz_complexity_tier"] = composite_tier
            st.session_state["wiz_complexity_multiplier"] = multiplier
            st.session_state.wiz_step = 3
            st.rerun()
