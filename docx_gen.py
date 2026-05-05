"""
ECA-format .docx generator.
Mirrors ECA_Detring_Statement_of_Work_4_27_2026.pdf layout exactly.
"""

import io
import datetime
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from constants import TEAM_MEMBERS

# ECA brand colors
NAVY = RGBColor(0x1E, 0x3A, 0x5F)
RED = RGBColor(0xC0, 0x00, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)


def _set_cell_bg(cell, hex_color: str) -> None:
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def _add_run(para, text: str, bold=False, italic=False, size=10, color: RGBColor | None = None) -> None:
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color


def _heading(doc: Document, text: str, level: int = 1) -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(8)
    para.paragraph_format.space_after = Pt(4)
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = NAVY


def _set_table_border(table) -> None:
    """Apply simple borders to all cells in a table."""
    for row in table.rows:
        for cell in row.cells:
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            tcBorders = OxmlElement("w:tcBorders")
            for side in ("top", "left", "bottom", "right"):
                border = OxmlElement(f"w:{side}")
                border.set(qn("w:val"), "single")
                border.set(qn("w:sz"), "4")
                border.set(qn("w:color"), "1E3A5F")
                tcBorders.append(border)
            tcPr.append(tcBorders)


def _format_date(d) -> str:
    if isinstance(d, (datetime.date, datetime.datetime)):
        return d.strftime("%B %d, %Y")
    return str(d)


def generate_sow_docx(state: dict) -> bytes:
    doc = Document()

    # ── Page margins ─────────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.25)

    # ── Helper: pull state ────────────────────────────────────────────
    def g(key, default=""):
        return state.get(key, default) or default

    client_name = g("wiz_client_name")
    client_contact = g("wiz_client_contact")
    client_address1 = g("wiz_client_address1")
    client_address2 = g("wiz_client_address2")
    project_type = g("wiz_project_type")
    basin = g("wiz_basin")
    job_code = g("wiz_job_code")
    sow_date = g("wiz_sow_date", datetime.date.today())
    well_count = state.get("wiz_well_count", 0)
    timeline_weeks = state.get("wiz_timeline_weeks", 4)
    revised = state.get("wiz_revised", False)
    team = state.get("wiz_team_members", list(TEAM_MEMBERS.keys())[:2])
    tasks = state.get("wiz_tasks", [])
    deliverables = state.get("wiz_deliverables", [])
    rates = state.get("wiz_rates", {})
    fee_structure = g("wiz_fee_structure", "lump_tm")
    lumpsum_override = state.get("wiz_lumpsum_override", 0.0)
    tm_rate = state.get("wiz_tm_rate", 0.0)
    notes = g("wiz_notes")

    date_str = _format_date(sow_date)

    # ── HEADER: date left | "Original ☒ / Revised ☐" right ──────────
    header_table = doc.add_table(rows=1, cols=2)
    header_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_table.style = "Table Grid"
    # remove borders by setting to none
    for row in header_table.rows:
        for cell in row.cells:
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            tcBorders = OxmlElement("w:tcBorders")
            for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
                border = OxmlElement(f"w:{side}")
                border.set(qn("w:val"), "none")
                border.set(qn("w:sz"), "0")
                border.set(qn("w:color"), "auto")
                tcBorders.append(border)
            tcPr.append(tcBorders)

    left_cell = header_table.cell(0, 0)
    right_cell = header_table.cell(0, 1)

    lp = left_cell.paragraphs[0]
    _add_run(lp, date_str, bold=True, size=10, color=NAVY)

    rp = right_cell.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    orig_box = "☒" if not revised else "☐"
    rev_box = "☒" if revised else "☐"
    _add_run(rp, f"Original {orig_box}   Revised {rev_box}", size=9)

    doc.add_paragraph()

    # ── Firm name / logo placeholder ──────────────────────────────────
    firm_para = doc.add_paragraph()
    firm_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _add_run(firm_para, "ENERGY CAPITAL ADVISORS", bold=True, size=14, color=NAVY)
    doc.add_paragraph()
    _add_run(doc.add_paragraph(), "Schaper Energy LLC (SIPC)", size=9, color=NAVY)

    doc.add_paragraph()

    # ── Client address block ──────────────────────────────────────────
    addr_para = doc.add_paragraph()
    _add_run(addr_para, client_name, bold=True, size=10)
    if client_address1:
        doc.add_paragraph(client_address1).paragraph_format.space_after = Pt(0)
    if client_address2:
        doc.add_paragraph(client_address2).paragraph_format.space_after = Pt(0)

    doc.add_paragraph()

    # RE: line
    re_para = doc.add_paragraph()
    _add_run(re_para, "RE: ", bold=True, size=10)
    re_desc = f"Statement of Work — {project_type}"
    if basin:
        re_desc += f" ({basin})"
    if well_count:
        re_desc += f" — {well_count} Wells"
    if job_code:
        re_desc += f" | {job_code}"
    _add_run(re_para, re_desc, size=10)

    doc.add_paragraph()

    # Salutation
    salutation = doc.add_paragraph()
    contact_first = client_contact.split()[0] if client_contact else client_name
    _add_run(salutation, f"Dear {contact_first},", size=10)

    doc.add_paragraph()
    intro = doc.add_paragraph()
    _add_run(
        intro,
        f"Thank you for the opportunity to submit this Statement of Work. "
        f"Energy Capital Advisors (ECA) / Schaper Energy LLC is pleased to provide "
        f"petroleum engineering consulting services as described below.",
        size=10,
    )
    doc.add_paragraph()

    # ── Section 1.0 PROJECT TEAM ──────────────────────────────────────
    _heading(doc, "1.0  PROJECT TEAM")
    team_table = doc.add_table(rows=1, cols=3)
    team_table.style = "Table Grid"
    _set_table_border(team_table)

    hdr = team_table.rows[0]
    for i, label in enumerate(["Name", "Title", "Role"]):
        cell = hdr.cells[i]
        _set_cell_bg(cell, "1E3A5F")
        p = cell.paragraphs[0]
        _add_run(p, label, bold=True, size=9, color=WHITE)

    for member in team:
        info = TEAM_MEMBERS.get(member, {"title": "Engineer", "default_rate": 225})
        row = team_table.add_row()
        row.cells[0].text = member
        row.cells[1].text = info["title"]
        row.cells[2].text = "Lead" if member == team[0] else "Support"
        for cell in row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(9)

    doc.add_paragraph()

    # ── Section 2.0 SERVICES PROVIDED ────────────────────────────────
    _heading(doc, "2.0  SERVICES PROVIDED")
    task1_para = doc.add_paragraph()
    _add_run(task1_para, "Task 1 — Scope of Services (Lump Sum)", bold=True, size=10, color=NAVY)
    doc.add_paragraph()

    for idx, task in enumerate(tasks, 1):
        task_para = doc.add_paragraph(style="List Number")
        task_para.paragraph_format.left_indent = Inches(0.25)
        _add_run(task_para, f"{task['name']}", bold=True, size=10)
        if task.get("description"):
            desc_para = doc.add_paragraph()
            desc_para.paragraph_format.left_indent = Inches(0.5)
            desc_para.paragraph_format.space_before = Pt(0)
            _add_run(desc_para, task["description"], size=9)

    if fee_structure in ("lump_tm", "tm"):
        doc.add_paragraph()
        task2_para = doc.add_paragraph()
        _add_run(task2_para, "Task 2 — Additional Services (T&M Supplemental)", bold=True, size=10, color=NAVY)
        tm_desc = doc.add_paragraph()
        _add_run(
            tm_desc,
            f"Additional consulting services beyond Task 1 scope will be billed on a "
            f"time-and-materials basis at ${tm_rate:,.0f}/hr. Work under Task 2 requires "
            f"written authorization prior to commencement.",
            size=9,
        )

    doc.add_paragraph()

    # ── Section 3.0 PROJECT TIMELINE ─────────────────────────────────
    _heading(doc, "3.0  PROJECT TIMELINE")

    start_date = sow_date if isinstance(sow_date, datetime.date) else datetime.date.today()
    kickoff = start_date + datetime.timedelta(days=3)
    draft_date = start_date + datetime.timedelta(weeks=max(1, timeline_weeks - 1))
    final_date = start_date + datetime.timedelta(weeks=timeline_weeks)

    timeline_data = [
        ("Project Kickoff", _format_date(kickoff), "1 day", "Client + ECA"),
        ("Data Review & QC", _format_date(kickoff), f"{max(1, timeline_weeks//3)} weeks", "ECA"),
        ("Draft Deliverable", _format_date(draft_date), "—", "ECA → Client"),
        ("Final Deliverable", _format_date(final_date), "—", "ECA → Client"),
    ]

    tl_table = doc.add_table(rows=1, cols=4)
    tl_table.style = "Table Grid"
    _set_table_border(tl_table)

    for i, label in enumerate(["Milestone", "Target Date", "Duration", "Responsible"]):
        cell = tl_table.rows[0].cells[i]
        _set_cell_bg(cell, "1E3A5F")
        _add_run(cell.paragraphs[0], label, bold=True, size=9, color=WHITE)

    for milestone, date, duration, responsible in timeline_data:
        row = tl_table.add_row()
        row.cells[0].text = milestone
        row.cells[1].text = date
        row.cells[2].text = duration
        row.cells[3].text = responsible
        for cell in row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(9)

    doc.add_paragraph()

    # ── Section 4.0 PROJECT DELIVERABLES ─────────────────────────────
    _heading(doc, "4.0  PROJECT DELIVERABLES")

    deliv_table = doc.add_table(rows=1, cols=2)
    deliv_table.style = "Table Grid"
    _set_table_border(deliv_table)

    for i, label in enumerate(["#", "Deliverable"]):
        cell = deliv_table.rows[0].cells[i]
        _set_cell_bg(cell, "1E3A5F")
        _add_run(cell.paragraphs[0], label, bold=True, size=9, color=WHITE)

    for i, deliv in enumerate(deliverables, 1):
        row = deliv_table.add_row()
        row.cells[0].text = str(i)
        row.cells[1].text = deliv
        for cell in row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(9)

    doc.add_paragraph()

    # ── Section 5.0 PROJECT FEE SCHEDULE ─────────────────────────────
    _heading(doc, "5.0  PROJECT FEE SCHEDULE")

    # Compute totals
    total_by_role: dict[str, float] = {}
    for task in tasks:
        for role, hrs in task["hours"].items():
            if role in team:
                total_by_role[role] = total_by_role.get(role, 0.0) + hrs

    auto_lump = sum(total_by_role.get(r, 0) * rates.get(r, 0) for r in team)
    lump_fee = lumpsum_override if lumpsum_override > 0 else auto_lump

    fee_table = doc.add_table(rows=1, cols=5)
    fee_table.style = "Table Grid"
    _set_table_border(fee_table)

    for i, label in enumerate(["Task", "Role", "Hours", "Rate ($/hr)", "Amount"]):
        cell = fee_table.rows[0].cells[i]
        _set_cell_bg(cell, "1E3A5F")
        _add_run(cell.paragraphs[0], label, bold=True, size=9, color=WHITE)

    for role in team:
        hrs = total_by_role.get(role, 0.0)
        rate = rates.get(role, 0.0)
        row = fee_table.add_row()
        row.cells[0].text = "Task 1"
        row.cells[1].text = role
        row.cells[2].text = str(hrs)
        row.cells[3].text = f"${rate:,.0f}"
        row.cells[4].text = f"${hrs * rate:,.0f}"
        for cell in row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(9)

    # Lump sum total row
    total_row = fee_table.add_row()
    _set_cell_bg(total_row.cells[0], "E8EEF7")
    total_row.cells[0].merge(total_row.cells[3])
    total_row.cells[0].text = "Task 1 — Lump Sum Total"
    total_row.cells[0].paragraphs[0].runs[0].bold = True
    total_row.cells[0].paragraphs[0].runs[0].font.size = Pt(9)
    total_row.cells[4].text = f"${lump_fee:,.0f}"
    run = total_row.cells[4].paragraphs[0].add_run()
    total_row.cells[4].paragraphs[0].runs[0].bold = True
    total_row.cells[4].paragraphs[0].runs[0].font.size = Pt(9)

    if fee_structure in ("lump_tm", "tm"):
        tm_row = fee_table.add_row()
        tm_row.cells[0].text = "Task 2"
        tm_row.cells[1].text = "Supplemental T&M"
        tm_row.cells[2].text = "As needed"
        tm_row.cells[3].text = f"${tm_rate:,.0f}/hr"
        tm_row.cells[4].text = "Per actuals"
        for cell in tm_row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            cell.paragraphs[0].runs[0].italic = True

    doc.add_paragraph()

    # ── Section 6.0 OTHER SOW-SPECIFIC TERMS ─────────────────────────
    _heading(doc, "6.0  OTHER SOW-SPECIFIC TERMS")

    terms = [
        "All data provided by Client will be treated as confidential and used solely for this engagement.",
        "ECA reserves the right to adjust scope and fees if project data materially differs from the description above.",
        "Invoices are due net 30 days. A late fee of 1.5% per month applies to overdue balances.",
        "This SOW is subject to the Agreement Terms and Conditions attached hereto.",
    ]
    if notes:
        terms.append(f"Additional notes: {notes}")

    for i, term in enumerate(terms, 1):
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.left_indent = Inches(0.25)
        _add_run(p, term, size=9)

    doc.add_paragraph()

    # ── Signature block — ECA ─────────────────────────────────────────
    sig_para = doc.add_paragraph()
    _add_run(sig_para, "Respectfully submitted,", size=10)
    doc.add_paragraph()
    sig_name = doc.add_paragraph()
    _add_run(sig_name, "Andrew Schaper, P.E.", bold=True, size=10)
    _add_run(doc.add_paragraph(), "Principal, Energy Capital Advisors", size=9)
    _add_run(doc.add_paragraph(), "713-515-4620 | andrew@schaperintl.com", size=9)

    # ── Page break → T&C page ─────────────────────────────────────────
    doc.add_page_break()

    tc_title = doc.add_paragraph()
    tc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _add_run(tc_title, "AGREEMENT TERMS AND CONDITIONS", bold=True, size=12, color=NAVY)
    doc.add_paragraph()

    tc_clauses = [
        ("1. Scope of Services", "The services to be performed are limited to those described in the attached Statement of Work. Any additional services will require a written amendment."),
        ("2. Payment Terms", "Client agrees to pay invoices within thirty (30) days of receipt. ECA reserves the right to suspend work on overdue accounts."),
        ("3. Confidentiality", "Both parties agree to maintain the confidentiality of proprietary information exchanged during this engagement and not to disclose such information to third parties without prior written consent."),
        ("4. Ownership of Work Product", "Upon receipt of full payment, Client shall own all deliverables produced under this SOW. ECA retains the right to reference the engagement for marketing purposes unless otherwise agreed."),
        ("5. Limitation of Liability", "ECA's liability under this Agreement shall not exceed the total fees paid under the applicable SOW. ECA shall not be liable for indirect, consequential, or punitive damages."),
        ("6. Governing Law", "This Agreement shall be governed by the laws of the State of Texas, without regard to conflict of law principles."),
        ("7. Dispute Resolution", "Any disputes shall first be subject to good-faith negotiation. If unresolved, disputes shall be submitted to binding arbitration in Houston, Texas under AAA Commercial Rules."),
        ("8. Termination", "Either party may terminate this Agreement upon ten (10) days' written notice. Client shall pay for all work performed through the termination date."),
    ]

    for heading_text, body_text in tc_clauses:
        h = doc.add_paragraph()
        _add_run(h, heading_text, bold=True, size=10, color=NAVY)
        b = doc.add_paragraph()
        _add_run(b, body_text, size=9)
        b.paragraph_format.space_after = Pt(6)

    doc.add_paragraph()

    # ── Dual-party signature block ────────────────────────────────────
    sig_table = doc.add_table(rows=4, cols=2)
    sig_table.style = "Table Grid"
    for row in sig_table.rows:
        for cell in row.cells:
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            tcBorders = OxmlElement("w:tcBorders")
            for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
                border = OxmlElement(f"w:{side}")
                border.set(qn("w:val"), "none" if side not in ("bottom",) else "single")
                border.set(qn("w:sz"), "4")
                border.set(qn("w:color"), "1E3A5F")
                tcBorders.append(border)
            tcPr.append(tcBorders)

    labels = [
        ("Energy Capital Advisors / Schaper Energy LLC", client_name or "Client"),
        ("Authorized Signature", "Authorized Signature"),
        ("Andrew Schaper, P.E. — Principal", "Name / Title"),
        (date_str, "Date"),
    ]
    for r_idx, (eca_text, client_text) in enumerate(labels):
        sig_table.cell(r_idx, 0).text = eca_text
        sig_table.cell(r_idx, 1).text = client_text
        for c_idx in range(2):
            p = sig_table.cell(r_idx, c_idx).paragraphs[0]
            if r_idx == 0:
                p.runs[0].bold = True
                p.runs[0].font.color.rgb = NAVY
            p.runs[0].font.size = Pt(9)

    # ── Footer ────────────────────────────────────────────────────────
    for section in doc.sections:
        footer = section.footer
        footer_para = footer.paragraphs[0]
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Red rule above footer via paragraph border
        pPr = footer_para._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        top_bdr = OxmlElement("w:top")
        top_bdr.set(qn("w:val"), "single")
        top_bdr.set(qn("w:sz"), "6")
        top_bdr.set(qn("w:color"), "C00000")
        top_bdr.set(qn("w:space"), "4")
        pBdr.append(top_bdr)
        pPr.append(pBdr)

        _add_run(footer_para, "Energy Capital Advisors  |  Statement of Work Proposal  |  ", size=8, color=NAVY)
        _add_run(footer_para, date_str, size=8, color=NAVY)

    # ── Serialize ─────────────────────────────────────────────────────
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()
