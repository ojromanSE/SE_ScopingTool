"""
Claude API call → structured JSON extraction of project fields + complexity pre-scores.
Uses claude-sonnet-4-20250514 via the Anthropic SDK.
"""

import json
import streamlit as st
import anthropic

SYSTEM_PROMPT = """\
You are a petroleum engineering consulting project analyst at Energy Capital Advisors (ECA).
Your job is to read a free-text project description and extract structured information.

Return ONLY a JSON object (no markdown fences, no explanation) with this schema:
{
  "client_name": "string or null",
  "client_contact": "string or null",
  "project_type": "string — pick closest from: PDP Evaluation / Reserves Certification | Full Reserves Report (1P/2P/3P) | A&D Due Diligence | Borrowing Base / RBL Support | Litigation Support / Expert Report | Type Curve Development | Decline Curve Analysis (DCA) | ARIES Database Build / Migration | Economic Optimization | Other",
  "basin": "string — pick closest from: Eagle Ford | Permian (Midland) | Permian (Delaware) | DJ Basin | Haynesville | Marcellus / Utica | Bakken / Williston | Mid-Continent | Gulf of Mexico | Multiple / National | Other",
  "well_count": integer or null,
  "rescat_count": integer or null,
  "timeline_weeks": integer or null,
  "notes": "string — any other relevant details from the text",
  "complexity_scores": {
    "source": integer 1-5 or null,
    "scale": integer 1-5 or null,
    "ownership": integer 1-5 or null,
    "sidefile": integer 1-5 or null,
    "forecast": integer 1-5 or null,
    "deliverable": integer 1-5 or null
  }
}

For complexity_scores, use null if you cannot determine a score from the text.
Score 1=minimal, 3=moderate, 5=maximum complexity.
"""


def parse_project_text(raw_text: str) -> dict:
    """Send raw text to Claude and return parsed project dict."""
    client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": raw_text}],
    )

    raw_json = message.content[0].text.strip()
    return json.loads(raw_json)
