import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

NAVY = RGBColor(0x0B, 0x1B, 0x3D)
TEAL = RGBColor(0x00, 0xA8, 0x96)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_COL = RGBColor(0xE2, 0xE8, 0xF0)

def add_visual_slide(prs, title_text, subtitle_text, img_path, slide_num_str):
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)

    # 1. Background rectangle (#F8FAFC)
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_LIGHT
    bg.line.fill.background()

    # 2. Header text box matching existing slides (0.80, 0.50, 11.73, 1.20)
    hdr = slide.shapes.add_textbox(Inches(0.80), Inches(0.45), Inches(11.73), Inches(1.15))
    tf = hdr.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = title_text
    r0.font.name = 'Segoe UI'
    r0.font.size = Pt(26)
    r0.font.bold = True
    r0.font.color.rgb = NAVY

    p1 = tf.add_paragraph()
    p1.space_before = Pt(3)
    r1 = p1.add_run()
    r1.text = subtitle_text
    r1.font.name = 'Segoe UI'
    r1.font.size = Pt(13)
    r1.font.color.rgb = SLATE

    # 3. White card container for diagram
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(1.68), Inches(12.03), Inches(5.18))
    card.adjustments[0] = 0.02
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BORDER_COL
    card.line.width = Pt(1.0)

    # 4. Insert high-res PNG centered inside card
    slide.shapes.add_picture(img_path, Inches(0.80), Inches(1.75), width=Inches(11.73))

    # 5. Footer matching existing slides (0.80, 7.00, 11.73, 0.40)
    ftr = slide.shapes.add_textbox(Inches(0.80), Inches(7.00), Inches(11.73), Inches(0.38))
    ftf = ftr.text_frame
    fp0 = ftf.paragraphs[0]
    fr0 = fp0.add_run()
    fr0.text = "SMART PROOF-OF-DELIVERY • PROJECT IoT"
    fr0.font.name = 'Segoe UI'
    fr0.font.size = Pt(9)
    fr0.font.color.rgb = MUTED

    fp1 = ftf.add_paragraph()
    fp1.alignment = PP_ALIGN.RIGHT
    fr1 = fp1.add_run()
    fr1.text = slide_num_str
    fr1.font.name = 'Segoe UI'
    fr1.font.size = Pt(9)
    fr1.font.bold = True
    fr1.font.color.rgb = NAVY

    return slide

def move_slide(prs, old_index, new_index):
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    el = slides[old_index]
    xml_slides.remove(el)
    xml_slides.insert(new_index, el)

def renumber_deck(prs):
    # Renumber header prefixes (e.g. "06 • ...") and footer page numbers ("02" .. "23")
    section_counter = 1
    for idx, slide in enumerate(prs.slides):
        slide_num = idx + 1
        if slide_num == 1 or slide_num == len(prs.slides):
            continue
        for sh in slide.shapes:
            if not sh.has_text_frame:
                continue
            txt = sh.text_frame.text.strip()
            # Header pattern: "NN • Title"
            if re.match(r'^\d{2}\s*•\s*', txt):
                p0 = sh.text_frame.paragraphs[0]
                new_prefix = f"{section_counter:02d} • "
                full_p0 = p0.text
                updated_p0 = re.sub(r'^\d{2}\s*•\s*', new_prefix, full_p0)
                if p0.runs:
                    p0.runs[0].text = updated_p0
                    for extra_r in p0.runs[1:]:
                        extra_r.text = ""
                else:
                    p0.text = updated_p0
                section_counter += 1
            # Footer pattern
            elif "SMART PROOF-OF-DELIVERY • PROJECT IoT" in txt:
                if len(sh.text_frame.paragraphs) >= 2:
                    p_num = sh.text_frame.paragraphs[1]
                    if p_num.runs:
                        p_num.runs[0].text = f"{slide_num:02d}"
                        for extra_r in p_num.runs[1:]:
                            extra_r.text = ""
                    else:
                        p_num.text = f"{slide_num:02d}"

def main():
    pptx_path = "Smart_Proof_of_Delivery_Revised.pptx"
    prs = Presentation(pptx_path)

    # Check if already added (idempotency guard)
    existing_titles = " ".join(
        sh.text_frame.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    if "Estimated System Visualization" in existing_titles:
        print("Visual slides already present in PPTX. Skipping duplicate insertion.")
        return

    # Add Estimated System Visualization slide -> move to index 6 (Slide 7, right after Hardware + Firmware)
    add_visual_slide(
        prs,
        "06 • Estimated System Visualization",
        "Portable ESP8266 hardware prototype wiring illustration and integrated Leaflet.js + Random Forest web dashboard.",
        "Figure_PPT_System_Prototype_Mockup.png",
        "07"
    )
    move_slide(prs, len(prs.slides) - 1, 6)

    # Add Standard Flowchart slide -> move to index 8 (Slide 9, right after Data Acquisition Process)
    add_visual_slide(
        prs,
        "08 • System Verification Flowchart",
        "Standard end-to-end decision flowchart (Yes/No) covering RFID debouncing, GPS fix, Haversine geofencing, and authentication.",
        "Figure_PPT_Standard_Flowchart.png",
        "09"
    )
    move_slide(prs, len(prs.slides) - 1, 8)

    # Renumber section headers and slide footers cleanly
    renumber_deck(prs)

    prs.save(pptx_path)
    print(f"SUCCESS: Updated {pptx_path} ({len(prs.slides)} slides total).")

if __name__ == "__main__":
    main()
