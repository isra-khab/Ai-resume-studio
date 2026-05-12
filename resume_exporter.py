from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from io import BytesIO
from templates import TEMPLATES

def export_resume_docx(resume_text, template_name="Classic"):
    config = TEMPLATES.get(template_name, TEMPLATES["Classic"])
    doc = Document()

    # --- Page margins ---
    for section in doc.sections:
        section.top_margin    = Pt(36)
        section.bottom_margin = Pt(36)
        section.left_margin   = Pt(54)
        section.right_margin  = Pt(54)

    # --- Process lines ---
    lines = resume_text.strip().split("\n")

    for line in lines:
        line = line.strip()
        if not line:
            doc.add_paragraph("")
            continue

        # Detect section headers (ALL CAPS or ends with ":")
        is_header = line.isupper() or (line.endswith(":") and len(line) < 40)

        if is_header:
            para = doc.add_paragraph()
            run = para.add_run(line)
            run.bold = True
            run.font.name = config["font"]
            run.font.size = Pt(config["heading_size"])

            # Modern template: blue color on headers
            if config["accent_color"]:
                r, g, b = bytes.fromhex(config["accent_color"])
                run.font.color.rgb = RGBColor(r, g, b)

            # Divider line below header
            if config["section_divider"]:
                doc.add_paragraph("-" * 60)

        else:
            para = doc.add_paragraph(line)
            para.runs[0].font.name = config["font"]
            para.runs[0].font.size = Pt(config["font_size"])

    # --- Save to buffer ---
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer