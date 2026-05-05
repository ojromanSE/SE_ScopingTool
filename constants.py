"""Shared constants: project types, basins, team members, complexity dimensions, tasks, deliverables."""

PROJECT_TYPES = [
    "PDP Evaluation / Reserves Certification",
    "Full Reserves Report (1P/2P/3P)",
    "A&D Due Diligence",
    "Borrowing Base / RBL Support",
    "Litigation Support / Expert Report",
    "Type Curve Development",
    "Decline Curve Analysis (DCA)",
    "ARIES Database Build / Migration",
    "Economic Optimization",
    "Other",
]

BASINS = [
    "Eagle Ford",
    "Permian (Midland)",
    "Permian (Delaware)",
    "DJ Basin",
    "Haynesville",
    "Marcellus / Utica",
    "Bakken / Williston",
    "Mid-Continent",
    "Gulf of Mexico",
    "Multiple / National",
    "Other",
]

TEAM_MEMBERS = {
    "Andrew Schaper, P.E.": {
        "title": "Principal / Reservoir Engineer",
        "default_rate": 350,
    },
    "Oscar Roman": {
        "title": "Reservoir Engineer",
        "default_rate": 225,
    },
    "Support Staff": {
        "title": "Engineering Technician",
        "default_rate": 125,
    },
}

# 6 ARIES-aware complexity dimensions
COMPLEXITY_DIMENSIONS = {
    "source": {
        "label": "Source Platform & Data Quality",
        "weight": 0.20,
        "description": "Quality and format of input data (ARIES export, ValNav, PDF rebuild, etc.)",
        "options": {
            1: "Clean ARIES CSV / full AC_PROPERTY + AC_ECONOMIC export",
            2: "ARIES with minor gaps or export formatting issues",
            3: "ValNav or third-party economics software export",
            4: "Partial data — some PDFs or missing sidefiles",
            5: "Full rebuild from raw PDFs, scout tickets, or no digital data",
        },
    },
    "scale": {
        "label": "Well × ResCat Scale",
        "weight": 0.20,
        "description": "Number of wells multiplied by number of reserves categories",
        "options": {
            1: "< 25 wells, PDP only",
            2: "25–100 wells, PDP only",
            3: "25–100 wells, multi-category OR 100–500 wells PDP",
            4: "100–500 wells, multi-category",
            5: "> 500 wells or large multi-category portfolio",
        },
    },
    "ownership": {
        "label": "Ownership & Fiscal Structure",
        "weight": 0.20,
        "description": "Complexity of WI/NRI structure, stacked burdens, royalty variations",
        "options": {
            1: "Uniform WI/NRI across all wells",
            2: "Minor variations, < 3 distinct ownership groups",
            3: "Multiple WI/NRI tiers, some overrides",
            4: "Stacked burdens, production payments, complex royalties",
            5: "Non-operator interests, partnership accounting, litigation-grade chain of title",
        },
    },
    "sidefile": {
        "label": "Sidefile & Economic Assumptions",
        "weight": 0.25,
        "description": "Diversity and complexity of ARIES keyword families in AC_ECONOMIC",
        "options": {
            1: "Standard pricing + simple operating cost structure",
            2: "Differential pricing, basic gathering / transport",
            3: "Custom price decks, multiple cost streams, escalation schedules",
            4: "Hedge overlays, complex tax structures, NGL fractionation",
            5: "Full project economics, midstream dedications, custom keyword sidefiles",
        },
    },
    "forecast": {
        "label": "Forecast & Reserves Classification",
        "weight": 0.10,
        "description": "Scope of reserves categories and forecast methodology required",
        "options": {
            1: "PDP only — simple DCA on existing production",
            2: "PDP + PDNP with straightforward recompletion assumptions",
            3: "1P (Proved) full suite — PDP / PDNP / PUD",
            4: "1P + 2P (Probable) with type curve support",
            5: "Full PRMS 1P / 2P / 3P with probabilistic analysis",
        },
    },
    "deliverable": {
        "label": "Deliverable Standard & Iteration",
        "weight": 0.05,
        "description": "Required output format, review cycles, and external scrutiny",
        "options": {
            1: "Internal management summary — single draft",
            2: "Client-ready summary + ARIES file delivery",
            3: "Formal reserves report — one review cycle",
            4: "Lender / A&D report — bank-grade with two review cycles",
            5: "Court-ready expert report with full workpapers and deposition support",
        },
    },
}

COMPLEXITY_TIER_MULTIPLIERS = {1: 0.7, 2: 1.0, 3: 1.4, 4: 1.9, 5: 2.6}

# Base task templates (hours at tier 2 / standard complexity)
TASK_TEMPLATES = {
    "Project Setup & Data QC": {
        "description": "Initial project kick-off, data receipt, ARIES import QC, well count verification",
        "base_hours": {"Andrew Schaper, P.E.": 2, "Oscar Roman": 6, "Support Staff": 4},
    },
    "ARIES Database Build / Migration": {
        "description": "Build or migrate ARIES AC_PROPERTY and AC_ECONOMIC tables from source data",
        "base_hours": {"Andrew Schaper, P.E.": 4, "Oscar Roman": 16, "Support Staff": 8},
    },
    "Decline Curve Analysis (DCA)": {
        "description": "Fit Arps or stretched-exponential DCA to production history for all wells",
        "base_hours": {"Andrew Schaper, P.E.": 4, "Oscar Roman": 12, "Support Staff": 2},
    },
    "Type Curve Development": {
        "description": "Develop normalized type curves by zone / area from analogue production data",
        "base_hours": {"Andrew Schaper, P.E.": 6, "Oscar Roman": 20, "Support Staff": 4},
    },
    "Reserves Classification & Booking": {
        "description": "Classify and book reserves per SEC / PRMS definitions across all categories",
        "base_hours": {"Andrew Schaper, P.E.": 8, "Oscar Roman": 16, "Support Staff": 2},
    },
    "Economic Modeling": {
        "description": "Run full-cycle economics — pricing, costs, taxes, cash flow, NPV/IRR",
        "base_hours": {"Andrew Schaper, P.E.": 6, "Oscar Roman": 14, "Support Staff": 4},
    },
    "Ownership & Title Review": {
        "description": "Reconcile WI / NRI / ORRI across all wells; validate against lease records",
        "base_hours": {"Andrew Schaper, P.E.": 4, "Oscar Roman": 8, "Support Staff": 6},
    },
    "Report Writing & QA/QC": {
        "description": "Draft, review, and finalize the deliverable report with supporting exhibits",
        "base_hours": {"Andrew Schaper, P.E.": 8, "Oscar Roman": 12, "Support Staff": 2},
    },
    "Client Calls & Project Management": {
        "description": "Kickoff call, progress updates, data clarification, and internal PM",
        "base_hours": {"Andrew Schaper, P.E.": 4, "Oscar Roman": 4, "Support Staff": 0},
    },
    "Litigation Support / Expert Testimony": {
        "description": "Expert report preparation, deposition preparation, and testimony support",
        "base_hours": {"Andrew Schaper, P.E.": 16, "Oscar Roman": 24, "Support Staff": 8},
    },
}

DELIVERABLES_MAP = {
    "PDP Evaluation / Reserves Certification": [
        "Signed reserves certification letter",
        "ARIES database file (.aries or CSV export)",
        "Production forecast summary (Excel)",
        "Economic summary (NPV, IRR, cash flow by well)",
    ],
    "Full Reserves Report (1P/2P/3P)": [
        "Full PRMS reserves report (PDF)",
        "ARIES database file with all categories",
        "Reserves summary table (Excel)",
        "Type curve exhibit package",
        "Economic summary by category",
    ],
    "A&D Due Diligence": [
        "Due diligence summary memo",
        "Reserves and economics summary (Excel)",
        "Risk and upside assessment",
        "ARIES / economic model file",
    ],
    "Borrowing Base / RBL Support": [
        "Bank-format reserves and economics summary",
        "PDP-only NPV-10 calculation",
        "ARIES database file",
        "Lender presentation support (if required)",
    ],
    "Litigation Support / Expert Report": [
        "Expert report (court-ready PDF)",
        "Full workpaper set",
        "Rebuttal analysis (if applicable)",
        "Deposition preparation materials",
    ],
    "Type Curve Development": [
        "Type curve exhibit package (PDF + Excel)",
        "Normalized production dataset",
        "Type curve ARIES sidefile",
    ],
    "Decline Curve Analysis (DCA)": [
        "DCA summary by well (Excel)",
        "Production forecast file",
        "ARIES database file",
    ],
    "ARIES Database Build / Migration": [
        "Completed ARIES database (CSV export)",
        "Data QC log",
        "Sidefile documentation",
    ],
    "Economic Optimization": [
        "Economic optimization summary (Excel)",
        "Scenario analysis results",
        "Recommendation memo",
    ],
    "Other": [
        "Project deliverables as mutually agreed",
    ],
}

# ARIES keyword families for sidefile complexity scoring
KEYWORD_FAMILIES = {
    "pricing": ["OIL", "GAS", "NGL", "COND", "PRICE", "DIFF", "SHRINK", "BTU"],
    "costs": ["OPER", "WORKO", "COMPL", "CAPEX", "INVEST", "DRILLC", "FACIL"],
    "taxes": ["STTAX", "ADVAL", "PROD", "GATH", "TRANSPORT", "PROCESS"],
    "escalation": ["ESCAL", "INFLAT", "PRICE_ESC"],
    "ownership": ["WI", "NRI", "ORRI", "BURDEN", "ROYALTY", "OVERRD"],
    "hedging": ["HEDGE", "SWAP", "COLLAR", "PUT", "CALL", "DERIV"],
    "advanced": ["LOOKUP", "FORMULA", "CUSTOM", "MACRO", "PYTHON", "LINK"],
}
