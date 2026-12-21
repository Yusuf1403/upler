
# ---

## FILE: `Solution/08_generate_ppt.py`

# python
#!/usr/bin/env python3
# """
# 08_generate_ppt.py — generate SkyPoints_Solution.pptx (7 slides)

# Run once:
#     pip install python-pptx
#     python 08_generate_ppt.py

# Produces:
#     Solution/SkyPoints_Solution.pptx


from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

OUT = Path(__file__).parent / "SkyPoints_Solution.pptx"

# Colors
NAVY   = RGBColor(0x1F, 0x3A, 0x5F)
BLUE   = RGBColor(0x2E, 0x86, 0xDE)
GREEN  = RGBColor(0x27, 0xAE, 0x60)
RED    = RGBColor(0xE7, 0x4C, 0x3C)
ORANGE = RGBColor(0xE6, 0x7E, 0x22)
GREY   = RGBColor(0x6C, 0x7A, 0x89)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT  = RGBColor(0xF5, 0xF7, 0xFA)
INK    = RGBColor(0x25, 0x35, 0x49)
PALE_BLUE = RGBColor(0xE9, 0xF2, 0xFC)
PALE_GREEN = RGBColor(0xE8, 0xF6, 0xEE)
PALE_RED = RGBColor(0xFD, 0xED, 0xEB)
PALE_ORANGE = RGBColor(0xFE, 0xF2, 0xE6)


def add_title_slide(prs, title, subtitle):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.18), prs.slide_height)
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    kicker = s.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(7.7), Inches(0.4))
    kicker.text_frame.text = "SKYPOINTS  /  DATA ENGINEERING"
    kicker.text_frame.paragraphs[0].font.size = Pt(13)
    kicker.text_frame.paragraphs[0].font.bold = True
    kicker.text_frame.paragraphs[0].font.color.rgb = RGBColor(0x8E, 0xC5, 0xF4)

    tb = s.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(8.2), Inches(1.4))
    tf = tb.text_frame; tf.text = title
    tf.paragraphs[0].runs[0].font.size = Pt(36)
    tf.paragraphs[0].runs[0].font.bold = True
    tf.paragraphs[0].runs[0].font.color.rgb = WHITE
    tb2 = s.shapes.add_textbox(Inches(0.8), Inches(3.55), Inches(7.9), Inches(1.0))
    tf2 = tb2.text_frame; tf2.text = subtitle
    tf2.paragraphs[0].runs[0].font.size = Pt(18)
    tf2.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xD4, 0xE1, 0xEF)

    panel = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.25), Inches(1.85), Inches(3.25), Inches(3.7))
    panel.fill.solid()
    panel.fill.fore_color.rgb = RGBColor(0x2B, 0x49, 0x6D)
    panel.line.color.rgb = RGBColor(0x46, 0x68, 0x90)
    panel.text_frame.clear()
    panel.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    panel.text_frame.margin_left = Inches(0.25)
    panel.text_frame.margin_right = Inches(0.2)
    for i, label in enumerate(("RAW  →  STAGING", "QUALITY  →  HISTORY", "COUNTRY TARGETS")):
        p = panel.text_frame.paragraphs[0] if i == 0 else panel.text_frame.add_paragraph()
        p.text = label
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.space_after = Pt(20)


def add_section_slide(prs, title, bullets, color=BLUE):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    accent = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(0.43), Inches(0.16), Inches(0.62))
    accent.fill.solid()
    accent.fill.fore_color.rgb = color
    accent.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.9), Inches(0.4), Inches(11.9), Inches(0.72))
    tf = tb.text_frame; tf.text = title
    tf.paragraphs[0].runs[0].font.size = Pt(27)
    tf.paragraphs[0].runs[0].font.bold = True
    tf.paragraphs[0].runs[0].font.color.rgb = NAVY

    y = 1.42
    for text, lvl in bullets:
        row_h = 0.46 if lvl == 0 else 0.39
        x = 0.62 if lvl == 0 else 1.02
        width = 12.08 if lvl == 0 else 11.68
        card = s.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(width), Inches(row_h))
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE if lvl == 0 else PALE_BLUE
        card.line.color.rgb = RGBColor(0xE5, 0xE9, 0xEF)

        marker_size = 0.10 if lvl == 0 else 0.07
        marker = s.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(x + 0.18), Inches(y + (row_h - marker_size) / 2),
            Inches(marker_size), Inches(marker_size))
        marker.fill.solid()
        marker.fill.fore_color.rgb = color if lvl == 0 else GREY
        marker.line.fill.background()

        text_box = s.shapes.add_textbox(
            Inches(x + 0.43), Inches(y + 0.02), Inches(width - 0.58), Inches(row_h - 0.04))
        text_frame = text_box.text_frame
        text_frame.word_wrap = True
        text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        text_frame.margin_left = 0
        text_frame.margin_right = 0
        text_frame.margin_top = 0
        text_frame.margin_bottom = 0
        p = text_frame.paragraphs[0]
        p.text = text
        p.font.size = Pt(16 if lvl == 0 else 13)
        p.font.bold = lvl == 0
        p.font.color.rgb = INK if lvl == 0 else GREY
        y += row_h + 0.09

    add_footer(s, len(prs.slides))
    return s


def add_footer(slide, slide_number):
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(7.12), Inches(12.08), Inches(0.012))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xD8, 0xE0, 0xE8)
    line.line.fill.background()
    footer = slide.shapes.add_textbox(Inches(0.65), Inches(7.18), Inches(12), Inches(0.2))
    p = footer.text_frame.paragraphs[0]
    p.text = "SKYPOINTS  |  DATA ENGINEERING"
    p.font.size = Pt(8)
    p.font.bold = True
    p.font.color.rgb = GREY
    p.alignment = PP_ALIGN.RIGHT
    p.text += "     •     " + str(slide_number)


def add_flowchart_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    accent = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(0.43), Inches(0.16), Inches(0.62))
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.9), Inches(0.4), Inches(11.9), Inches(0.72))
    tb.text_frame.text = "Architecture — End-to-End Flow"
    title_run = tb.text_frame.paragraphs[0].runs[0]
    title_run.font.size = Pt(27)
    title_run.font.bold = True
    title_run.font.color.rgb = NAVY

    # Box specs: (x, y, width, height, title, subtitle, fill, accent)
    boxes = [
        (0.4, 1.4, 2.2, 1.0, "Source feeds", "USA · IND · AUS\nRedemption JSON", PALE_BLUE, BLUE),
        (3.0, 1.4, 2.6, 1.0, "Parse sources · 07", "country-specific dates", PALE_BLUE, BLUE),
        (6.0, 1.4, 2.6, 1.0, "Raw landing", "immutable · batch ID", WHITE, NAVY),
        (9.0, 1.4, 3.0, 1.0, "Staging · 02, 04", "typed data · JSON flatten", PALE_BLUE, BLUE),
        (6.0, 3.0, 2.6, 1.0, "Data quality · 05", "quarantine invalid rows", PALE_RED, RED),
        (9.0, 3.0, 3.0, 1.0, "Current members", "latest-record-wins", PALE_GREEN, GREEN),
        (6.0, 4.6, 2.6, 1.0, "Country history", "audited country moves", PALE_ORANGE, ORANGE),
        (9.0, 4.6, 3.0, 1.0, "Country targets", "USA · IND · AUS", PALE_GREEN, GREEN),
    ]
    for x, y, w, h, title, sub, fill_color, accent_color in boxes:
        shp = s.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
        shp.line.color.rgb = accent_color
        tf = shp.text_frame
        tf.clear()
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.12)
        tf.margin_right = Inches(0.12)
        tf.margin_top = Inches(0.05)
        tf.margin_bottom = Inches(0.05)

        title_p = tf.paragraphs[0]
        title_p.text = title
        title_p.alignment = PP_ALIGN.CENTER
        title_p.font.size = Pt(13)
        title_p.font.bold = True
        title_p.font.color.rgb = NAVY
        title_p.space_after = Pt(3)

        for line in sub.splitlines():
            subtitle_p = tf.add_paragraph()
            subtitle_p.text = line
            subtitle_p.alignment = PP_ALIGN.CENTER
            subtitle_p.font.size = Pt(9)
            subtitle_p.font.color.rgb = INK

    def arrow(x1, y1, x2, y2):
        ln = s.shapes.add_connector(2, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        ln.line.color.rgb = GREY
        ln.line.width = Pt(2)

    arrow(2.6, 1.9, 3.0, 1.9)     # Q → Parse
    arrow(5.6, 1.9, 6.0, 1.9)     # Parse → RAW
    arrow(8.6, 1.9, 9.0, 1.9)     # RAW → STG
    arrow(7.3, 2.4, 7.3, 3.0)     # RAW → DQ
    arrow(10.5, 2.4, 10.5, 3.0)   # STG → MEMBER_CURRENT
    arrow(7.3, 4.0, 7.3, 4.6)     # DQ → HISTORY
    arrow(10.5, 4.0, 10.5, 4.6)   # CURRENT → TARGETS
    add_footer(s, len(prs.slides))


def main():
    prs = Presentation()
    prs.slide_width  = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1 Title
    add_title_slide(
        prs,
        "SkyPoints — Data Engineer Assessment",
        "Production ELT: raw → staging → country targets → JSON flatten → DQ")

    # 2 Business problem
    add_section_slide(prs, "1. Business Problem", [
        ("Global airline loyalty program · millions of members in one DB", 0),
        ("Business wants ONE target table per country: USA, IND, AUS, …", 0),
        ("Daily source feeds:", 0),
        ("Member profile — pipe-delimited flat file", 1),
        ("Redemption — JSON from partner airlines", 1),
        ("Must scale to billions of records/day", 0),
        ("Must handle different date formats per country", 0),
        ("Must be auditable and idempotent", 0),
    ], color=BLUE)

    # 3 Flowchart
    add_flowchart_slide(prs)

    # 4 Data issues
    add_section_slide(prs, "2. Data Issues Found in Samples", [
        ("USA.csv — dates are MMDDYYYY, variable width", 0),
        ("6152022 = Jun 15 2022 · 1052022 = Oct 5 2022 (heuristic)", 1),
        ("IND.csv — header has 'Flight Date' (space) + extra column", 0),
        ("AUS.xlsx — invalid date 2021-13-13 · NULL DOB for Mike", 0),
        ("Spec lists Post Code at position 9 — detail record omits it", 0),
        ("Spec marks Member Name as key — WRONG, Member ID is key", 0),
        ("Staging sample: inconsistent member IDs (22345 vs 223457)", 0),
        ("All 7 issues are explicitly handled in 05_validations.sql", 0),
    ], color=ORANGE)

    # 5 Latest-wins
    add_section_slide(prs, "3. Latest-Record-Wins + Country Split", [
        ("Deterministic order (highest priority first):", 0),
        ("last_flight_date DESC NULLS LAST", 1),
        ("enrollment_date DESC NULLS LAST", 1),
        ("load_ts DESC", 1),
        ("source_row DESC", 1),
        ("Same input → same winner, regardless of batch arrival order", 0),
        ("Country move: delete from old target · upsert into new · audit row", 0),
        ("Idempotent via batch_id + MERGE", 0),
    ], color=GREEN)

    # 6 JSON + validations
    add_section_slide(prs, "4. JSON Flatten + Data Quality", [
        ("LATERAL FLATTEN → STG_REDEMPTION (typed columns)", 0),
        ("Join current profile: JOIN MEMBER_CURRENT ON member_id", 0),
        ("Join as-of history (SCD2) for historical accuracy", 0),
        ("DQ checks written as set-based SQL, not Python loops:", 0),
        ("mandatory member_id / name / enrollment_date", 1),
        ("duplicate member_id in batch · duplicate txn_id", 1),
        ("future dates · invalid DOB · invalid tier/status", 1),
        ("redemption for unknown member → WARN", 1),
        ("Bad rows go to DQ_RESULT — quarantined, never silently fixed", 0),
    ], color=RED)

    # 7 Test + close
    add_section_slide(prs, "5. Tests + Scale + Close", [
        ("pytest test/ -v → 7 date-parsing tests pass", 0),
        ("USA MMDDYYYY · IND MM/DD/YYYY · AUS YYYY-MM-DD", 1),
        ("Invalid 2021-13-13 → None (quarantined)", 1),
        ("Scale to billions/day:", 0),
        ("Snowflake COPY INTO (not row inserts)", 1),
        ("CLUSTER BY (country, member_id, ingest_date)", 1),
        ("Set-based DQ · batch_id idempotency", 1),
        ("Design principle:", 0),
        ("Land immutably · stage typed · merge deterministically ·", 1),
        ("validate set-based · quarantine instead of guess", 1),
    ], color=NAVY)

    prs.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()