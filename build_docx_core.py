import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def create_journal_doc():
    doc = Document()

    # 1. Page Margins (1 inch all around)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # 2. Base Normal Style
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)
    normal_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Helper Functions
    def add_p(text, bold_prefix="", italic_prefix="", space_after=6):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(space_after)
        if bold_prefix:
            run_b = p.add_run(bold_prefix)
            run_b.bold = True
            run_b.font.name = 'Times New Roman'
        if italic_prefix:
            run_i = p.add_run(italic_prefix)
            run_i.italic = True
            run_i.font.name = 'Times New Roman'
        run_t = p.add_run(text)
        run_t.font.name = 'Times New Roman'
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(13)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11.5)
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.italic = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        return p

    def add_table_caption(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.italic = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10)
        return p

    def add_figure_caption(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(12)
        run = p.add_run(text)
        run.italic = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10)
        return p

    def add_eq(eq_text, eq_num=""):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(eq_text)
        run.font.name = 'Cambria Math'
        run.font.size = Pt(11)
        if eq_num:
            run_num = p.add_run(f"\t\t{eq_num}")
            run_num.font.name = 'Times New Roman'
            run_num.font.size = Pt(11)
        return p

    def add_listing(code_text, caption=""):
        if caption:
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_cap.paragraph_format.space_before = Pt(8)
            p_cap.paragraph_format.space_after = Pt(3)
            p_cap.paragraph_format.keep_with_next = True
            r_cap = p_cap.add_run(caption)
            r_cap.bold = True
            r_cap.font.name = 'Times New Roman'
            r_cap.font.size = Pt(10)

        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(6.5)
        cell = tbl.cell(0, 0)
        
        # Border & Shading
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8F9FA"/>')
        cell._tc.get_or_add_tcPr().append(shd)
        tcBorders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
            f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
            f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="1A365D"/>\n'
            f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
            f'</w:tcBorders>'
        )
        cell._tc.get_or_add_tcPr().append(tcBorders)

        # Padding
        tcMar = OxmlElement('w:tcMar')
        for m, v in [('top', 140), ('bottom', 140), ('left', 180), ('right', 180)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(v))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        cell._tc.get_or_add_tcPr().append(tcMar)

        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        run = p.add_run(code_text)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(33, 37, 41)

        p_after = doc.add_paragraph()
        p_after.paragraph_format.space_after = Pt(6)

    def style_scientific_table(table, col_widths=None, alignments=None):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False

        # Set 3-line borders (Top & Bottom on table, inside none)
        tblPr = table._tbl.tblPr
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>\n'
            f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>\n'
            f'  <w:insideH w:val="none"/>\n'
            f'  <w:insideV w:val="none"/>\n'
            f'  <w:left w:val="none"/>\n'
            f'  <w:right w:val="none"/>\n'
            f'</w:tblBorders>'
        )
        tblPr.append(borders)

        for r_idx, row in enumerate(table.rows):
            is_header = (r_idx == 0)
            trPr = row._tr.get_or_add_trPr()
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            if is_header:
                trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

            for c_idx, cell in enumerate(row.cells):
                if col_widths and c_idx < len(col_widths):
                    cell.width = Inches(col_widths[c_idx])

                # Cell padding
                tcMar = OxmlElement('w:tcMar')
                for m, v in [('top', 80), ('bottom', 80), ('left', 120), ('right', 120)]:
                    node = OxmlElement(f'w:{m}')
                    node.set(qn('w:w'), str(v))
                    node.set(qn('w:type'), 'dxa')
                    tcMar.append(node)
                cell._tc.get_or_add_tcPr().append(tcMar)

                # Shading
                if is_header:
                    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="EBF2FA"/>')
                    cell._tc.get_or_add_tcPr().append(shd)
                    tcBorders = parse_xml(
                        f'<w:tcBorders {nsdecls("w")}>\n'
                        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>\n'
                        f'</w:tcBorders>'
                    )
                    cell._tc.get_or_add_tcPr().append(tcBorders)
                elif r_idx % 2 == 1:
                    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FAFBFD"/>')
                    cell._tc.get_or_add_tcPr().append(shd)

                for p in cell.paragraphs:
                    p.paragraph_format.line_spacing = 1.05
                    p.paragraph_format.space_after = Pt(2)
                    if alignments and c_idx < len(alignments):
                        p.alignment = alignments[c_idx]
                    else:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
                    for run in p.runs:
                        run.font.name = 'Times New Roman'
                        run.font.size = Pt(9.5)
                        if is_header:
                            run.bold = True

    # 3. Document Header (Title, Authors, Affiliations)
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(6)
    r_t = p_title.add_run("Smart Proof-of-Delivery: An IoT-Enabled Edge Architecture with Spatial Verification, Lightweight Telemetry, and Predictive Delay Analytics for Logistics Operations")
    r_t.bold = True
    r_t.font.name = 'Times New Roman'
    r_t.font.size = Pt(16)

    p_author = doc.add_paragraph()
    p_author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_author.paragraph_format.space_after = Pt(2)
    r_a = p_author.add_run("Kelompok YNTKTS (IoT Engineering Team)")
    r_a.bold = True
    r_a.font.name = 'Times New Roman'
    r_a.font.size = Pt(11)

    p_affil = doc.add_paragraph()
    p_affil.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_affil.paragraph_format.space_after = Pt(14)
    r_af = p_affil.add_run("Department of Informatics / Electrical Engineering, Faculty of Engineering\nCourse: Internet of Things (Semester 7)")
    r_af.italic = True
    r_af.font.name = 'Times New Roman'
    r_af.font.size = Pt(10)

    # Abstract & Keywords Box
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.left_indent = Inches(0.4)
    p_abs.paragraph_format.right_indent = Inches(0.4)
    p_abs.paragraph_format.line_spacing = 1.15
    p_abs.paragraph_format.space_after = Pt(6)
    r_ab_label = p_abs.add_run("Abstract—")
    r_ab_label.bold = True
    r_ab_label.italic = True
    r_ab_label.font.name = 'Times New Roman'
    r_ab_label.font.size = Pt(10)
    r_ab_body = p_abs.add_run(
        "Last-mile delivery is widely recognized as the most expensive and dispute-prone phase of supply chain logistics, "
        "frequently suffering from lost physical documentation and \"phantom deliveries\" where couriers falsely confirm drop-offs. "
        "This study presents Smart Proof-of-Delivery (Smart PoD), an edge IoT system integrating an ESP8266 NodeMCU microcontroller, "
        "a u-blox Neo-6M GPS receiver, an RC522 RFID reader, and a lightweight MQTT telemetry pipeline. Spatial authenticity is enforced "
        "through the Haversine great-circle distance algorithm against a pre-registered 50-meter geofence, while physical recipient handover "
        "is validated via 13.56 MHz RFID token presentation. To anticipate operational bottlenecks before arrival, a Random Forest classification "
        "pipeline was formulated to predict transit delay risks at dispatch time. Empirical benchmarks demonstrate that MQTT QoS 0 reduces "
        "transmission latency by 72.6% (242.4 ms vs. 886.1 ms) and conserves bandwidth by 67.5% (384 bytes vs. 1,180 bytes) compared to "
        "conventional HTTP REST POST. Across 60 physical field trials, the two-factor authentication mechanism achieved a 100% success rate "
        "in detecting location spoofing and unauthorized recipient attempts. Furthermore, the Random Forest model achieved 91.50% classification "
        "accuracy, an 85.22% F1-score, and an ROC-AUC of 0.9420, significantly outperforming Decision Tree (84.50% Acc) and Logistic Regression "
        "(78.50% Acc) baselines. The proposed prototype provides a cost-effective (< Rp 75.000 incremental BOM) and tamper-evident architecture "
        "suitable for deployment in resource-constrained logistics fleets."
    )
    r_ab_body.font.name = 'Times New Roman'
    r_ab_body.font.size = Pt(10)

    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.left_indent = Inches(0.4)
    p_kw.paragraph_format.right_indent = Inches(0.4)
    p_kw.paragraph_format.space_after = Pt(16)
    r_kw_label = p_kw.add_run("Keywords—")
    r_kw_label.bold = True
    r_kw_label.italic = True
    r_kw_label.font.name = 'Times New Roman'
    r_kw_label.font.size = Pt(10)
    r_kw_body = p_kw.add_run("Internet of Things (IoT), Proof-of-Delivery, ESP8266, Geofencing, MQTT, Random Forest, Last-Mile Logistics.")
    r_kw_body.font.name = 'Times New Roman'
    r_kw_body.font.size = Pt(10)

    print("Initialized document metadata and abstract.")
    return doc, {
        'add_p': add_p,
        'add_h1': add_h1,
        'add_h2': add_h2,
        'add_h3': add_h3,
        'add_table_caption': add_table_caption,
        'add_figure_caption': add_figure_caption,
        'add_eq': add_eq,
        'add_listing': add_listing,
        'style_scientific_table': style_scientific_table
    }

if __name__ == "__main__":
    doc, helpers = create_journal_doc()
    doc.save("test_init.docx")
    print("test_init.docx created successfully!")
