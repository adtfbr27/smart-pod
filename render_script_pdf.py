import os
import re
import subprocess
import html

md_path = "Presentation_Script_20_Minutes.md"
html_path = os.path.abspath("Presentation_Script_20_Minutes_temp.html")
pdf_path = os.path.abspath("Presentation_Script_20_Minutes.pdf")

with open(md_path, "r", encoding="utf-8") as f:
    md_text = f.read()

def inline_fmt(s):
    s = html.escape(s)
    # Replace LaTeX inline like $\le 50$
    s = s.replace("$\\le 50$", "&le; 50")
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
    return s

lines = md_text.splitlines()
out = []
in_table = False
in_ul = False
in_quote = False
quote_buf = []

def flush_quote():
    global in_quote, quote_buf
    if in_quote:
        body = "<br>".join(quote_buf)
        out.append(f'<div class="script-box">{body}</div>')
        quote_buf = []
        in_quote = False

def flush_ul():
    global in_ul
    if in_ul:
        out.append("</ul>")
        in_ul = False

def flush_table():
    global in_table
    if in_table:
        out.append("</tbody></table>")
        in_table = False

for i, raw in enumerate(lines):
    line = raw.strip()

    if not line:
        flush_quote()
        flush_ul()
        flush_table()
        continue

    if line == "---":
        flush_quote()
        flush_ul()
        flush_table()
        out.append("<hr>")
        continue

    # Blockquote
    if line.startswith(">"):
        flush_ul()
        flush_table()
        content = line.lstrip(">").strip()
        if content:
            in_quote = True
            quote_buf.append(inline_fmt(content))
        continue
    else:
        flush_quote()

    # Table
    if line.startswith("|") and line.endswith("|"):
        flush_ul()
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.match(r'^-+$', c) for c in cells):
            continue
        if not in_table:
            in_table = True
            out.append("<table><thead><tr>" + "".join(f"<th>{inline_fmt(c)}</th>" for c in cells) + "</tr></thead><tbody>")
        else:
            out.append("<tr>" + "".join(f"<td>{inline_fmt(c)}</td>" for c in cells) + "</tr>")
        continue
    else:
        flush_table()

    # Headings
    if line.startswith("# "):
        flush_ul()
        out.append(f"<h1>{inline_fmt(line[2:])}</h1>")
        continue
    if line.startswith("## "):
        flush_ul()
        out.append(f"<h2>{inline_fmt(line[3:])}</h2>")
        continue
    if line.startswith("### "):
        flush_ul()
        out.append(f"<h3>{inline_fmt(line[4:])}</h3>")
        continue

    # List items
    if re.match(r'^(\d+\.|-)\s+', line):
        if not in_ul:
            in_ul = True
            out.append("<ul>")
        item_text = re.sub(r'^(\d+\.|-)\s+', '', line)
        out.append(f"<li>{inline_fmt(item_text)}</li>")
        continue
    else:
        flush_ul()

    out.append(f"<p>{inline_fmt(line)}</p>")

flush_quote()
flush_ul()
flush_table()

html_doc = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Skrip Presentasi 20 Menit — Smart Proof-of-Delivery</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 16mm 18mm 16mm;
  }}
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.5;
    color: #1E293B;
    margin: 0;
    padding: 0;
  }}
  h1 {{
    font-size: 17pt;
    color: #0B1B3D;
    border-bottom: 3px solid #00A896;
    padding-bottom: 6px;
    margin-top: 0;
    margin-bottom: 10px;
  }}
  h2 {{
    font-size: 12.5pt;
    color: #FFFFFF;
    background: #0B1B3D;
    padding: 6px 12px;
    border-radius: 5px;
    margin-top: 18px;
    margin-bottom: 10px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.5pt;
    color: #007A6E;
    margin-top: 12px;
    margin-bottom: 4px;
    page-break-after: avoid;
  }}
  p {{
    margin: 4px 0 8px 0;
  }}
  hr {{
    border: none;
    border-top: 1px solid #CBD5E1;
    margin: 12px 0;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #0B1B3D;
    color: #FFFFFF;
    text-align: left;
    padding: 6px 8px;
    font-weight: 600;
  }}
  td {{
    border-bottom: 1px solid #E2E8F0;
    padding: 6px 8px;
  }}
  tr:nth-child(even) td {{
    background: #F8FAFC;
  }}
  .script-box {{
    background: #F8FAFC;
    border-left: 4px solid #00A896;
    padding: 8px 12px;
    margin: 4px 0 10px 0;
    border-radius: 0 5px 5px 0;
    text-align: justify;
    page-break-inside: avoid;
  }}
  code {{
    font-family: Consolas, monospace;
    font-size: 9pt;
    background: #EEF2F7;
    color: #0B1B3D;
    padding: 1px 4px;
    border-radius: 3px;
  }}
  ul {{
    margin: 4px 0 10px 0;
    padding-left: 20px;
  }}
  li {{
    margin-bottom: 5px;
    text-align: justify;
  }}
</style>
</head>
<body>
{"".join(out)}
</body>
</html>
"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_doc)

edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
cmd = [
    edge_exe,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={pdf_path}",
    "file:///" + html_path.replace("\\", "/")
]

res = subprocess.run(cmd, capture_output=True, text=True)
if os.path.exists(pdf_path):
    print(f"SUCCESS: Generated {pdf_path} ({os.path.getsize(pdf_path):,} bytes)")
    os.remove(html_path)
else:
    print("FAILED:", res.stderr)
