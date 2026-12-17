#!/usr/bin/env python3
"""Build a Sinhala book (PDF, DOCX, EPUB, HTML) from Markdown. Standard library only.

  python build_book.py manuscript/            --out out/my-book --formats pdf,docx,epub,html
  python build_book.py poem.md                --out out/poems --layout poetry
  python build_book.py story.md               --out out/story --layout children --formats pdf

Input: one .md file, or a folder of .md files (built in filename order: 00-front.md,
01-chapter.md, ...). Optional metadata block at the top of the first file:

  ---
  title: හිරු බසින ගම
  subtitle: නවකතාවක්
  author: කතුවරයාගේ නම
  year: 2026
  dedication: මගේ අම්මාට
  isbn:
  publisher:
  layout: novel          # novel | poetry | children | exam
  (exam layout also reads: institute, exam, time, total, instructions)
  font: serif            # serif | sans
  size: demy             # demy | a5 | a4 | square
  ---

Markdown supported: # chapter (starts a new page), ## / ### headings, paragraphs,
**bold**, *italic*, > quote, *** scene break, <!-- page --> page break,
```poem fenced blocks (line breaks and stanzas kept), ![caption](image.png).

PDF is printed with a locally installed Chrome/Chromium/Edge (it shapes Sinhala correctly;
many PDF libraries do not). If none is found, the HTML is written and you can print it to PDF
from any browser. DOCX references the font by name: install the fonts in ../assets/fonts on the
reader's machine (Windows has Iskoola Pota, macOS has Sinhala MN as fallbacks).
"""
import argparse
import base64
import datetime
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts")
FONT_FILES = {
    "serif": ("Noto Serif Sinhala", "NotoSerifSinhala-Regular.ttf", "NotoSerifSinhala-Bold.ttf"),
    "sans": ("Noto Sans Sinhala", "NotoSansSinhala-Regular.ttf", "NotoSansSinhala-Bold.ttf"),
}
SIZES = {"demy": ("140mm", "216mm"), "a5": ("148mm", "210mm"), "a4": ("210mm", "297mm"), "square": ("203mm", "203mm")}
LAYOUTS = {
    "novel": {"font": "serif", "size": "demy", "pt": 12, "lh": 1.8},
    "poetry": {"font": "serif", "size": "demy", "pt": 12.5, "lh": 1.9},
    "children": {"font": "sans", "size": "square", "pt": 18, "lh": 1.7},
    "exam": {"font": "sans", "size": "a4", "pt": 11, "lh": 1.65},
}

# ---------------------------------------------------------------- parsing

def read_sources(path):
    if os.path.isdir(path):
        files = sorted(f for f in os.listdir(path) if f.endswith(".md"))
        return [(os.path.join(path, f), open(os.path.join(path, f), encoding="utf-8").read()) for f in files]
    return [(path, open(path, encoding="utf-8").read())]


def split_meta(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.split(" #")[0].strip()
    return meta, text[m.end():]


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", s)
    return s


def parse(text, base_dir, lines_mode=False):
    """Return a list of blocks: (kind, payload)."""
    blocks, para, lines = [], [], text.splitlines()

    def flush():
        if para:
            blocks.append(("p", " ".join(x.strip() for x in para)))
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if st.startswith("```"):
            flush()
            kind = st[3:].strip() or "poem"
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                body.append(lines[i].rstrip()); i += 1
            stanzas, cur = [], []
            for b in body:
                if b.strip():
                    cur.append(b.strip())
                elif cur:
                    stanzas.append(cur); cur = []
            if cur:
                stanzas.append(cur)
            blocks.append(("poem", stanzas))
        elif not st:
            flush()
        elif st == "<!-- page -->":
            flush(); blocks.append(("pagebreak", None))
        elif re.fullmatch(r"(\*\s*){3,}|(-\s*){3,}", st):
            flush(); blocks.append(("break", None))
        elif st.startswith("#"):
            flush()
            level = len(st) - len(st.lstrip("#"))
            blocks.append((f"h{min(level, 3)}", st[level:].strip()))
        elif st.startswith(">"):
            flush(); blocks.append(("quote", st.lstrip("> ").strip()))
        elif re.match(r"!\[(.*?)\]\((.+?)\)", st):
            flush()
            m = re.match(r"!\[(.*?)\]\((.+?)\)", st)
            blocks.append(("img", (m.group(1), os.path.join(base_dir, m.group(2)))))
        elif lines_mode:
            flush()
            kind = "marks" if re.fullmatch(r"\(ලකුණු.*\)", st) else "line"
            blocks.append((kind, st))
        else:
            para.append(line)
        i += 1
    flush()
    return blocks

# ---------------------------------------------------------------- HTML / PDF

def font_face(family, reg, bold, embed=True, rel="fonts/"):
    out = []
    for w, f in (("400", reg), ("700", bold)):
        if embed:
            data = base64.b64encode(open(os.path.join(FONTS, f), "rb").read()).decode()
            src = f"url(data:font/ttf;base64,{data}) format('truetype')"
        else:
            src = f"url('{rel}{f}') format('truetype')"
        out.append(f"@font-face{{font-family:'{family}';font-weight:{w};src:{src};}}")
    return "\n".join(out)


def css(meta, embed=True, rel="fonts/", paged=True):
    L = LAYOUTS.get(meta.get("layout", "novel"), LAYOUTS["novel"])
    family, reg, bold = FONT_FILES[meta.get("font") or L["font"]]
    w, h = SIZES[meta.get("size") or L["size"]]
    pt, lh = L["pt"], L["lh"]
    page = f"""
@page {{ size: {w} {h}; margin: 18mm 16mm 20mm 16mm;
  @bottom-center {{ content: counter(page); font-family:'{family}'; font-size: 9pt; color:#555; }} }}
@page :first {{ @bottom-center {{ content: none; }} }}
@page front {{ @bottom-center {{ content: none; }} }}
.front {{ page: front; }}""" if paged else ""
    return f"""{font_face(family, reg, bold, embed, rel)}
{page}
html {{ font-family:'{family}', 'Iskoola Pota', 'Sinhala MN', serif; font-size:{pt}pt; line-height:{lh}; color:#111; }}
body {{ margin:0 auto; max-width:{'none' if paged else '40em'}; padding:{'0' if paged else '1em'}; }}
p {{ margin:0 0 .2em; text-indent:1.5em; text-align:left; }}
h1 + p, h2 + p, h3 + p, .break + p, p.first {{ text-indent:0; }}
h1 {{ break-before:page; font-size:1.55em; text-align:center; margin:2.2em 0 1.4em; font-weight:700; }}
h2 {{ font-size:1.2em; margin:1.4em 0 .6em; }} h3 {{ font-size:1.05em; margin:1.2em 0 .5em; }}
.break {{ text-align:center; margin:1em 0; color:#666; }}
.pagebreak {{ break-after:page; }}
blockquote {{ margin:.8em 1.5em; font-style:italic; }}
.poem {{ margin:1em auto; width:fit-content; max-width:100%; }}
.stanza {{ margin:0 0 1.1em; break-inside:avoid; }}
.stanza div {{ text-indent:0; }}
figure {{ margin:1em 0; text-align:center; break-inside:avoid; }} figure img {{ max-width:100%; max-height:70vh; }}
figcaption {{ font-size:.85em; color:#444; }}
.title-page {{ text-align:center; padding-top:30%; break-after:page; }}
.title-page .t {{ font-size:2.1em; font-weight:700; line-height:1.4; }}
.title-page .s {{ font-size:1.15em; margin-top:.6em; }} .title-page .a {{ font-size:1.2em; margin-top:3em; }}
.copyright {{ font-size:.8em; padding-top:60%; break-after:page; }} .copyright p {{ text-indent:0; }}
.dedication {{ text-align:center; font-style:italic; padding-top:35%; break-after:page; }}
.toc {{ break-after:page; }} .toc h2 {{ text-align:center; }} .toc ol {{ list-style:none; padding:0; }}
.toc li {{ margin:.3em 0; }} .toc a {{ color:inherit; text-decoration:none; }}
""" + (EXAM_CSS if meta.get("layout") == "exam" else "")


EXAM_CSS = """
h1 { break-before:auto; font-size:1.3em; margin:.4em 0 .6em; }
h2 { text-align:center; font-size:1.1em; margin:1em 0 .5em; }
.ln { margin:.12em 0; text-indent:0; } .ln.sub { margin-left:1.2em; margin-top:.5em; } .ln.opt { margin-left:2.6em; }
.marks { text-align:right; font-weight:600; margin:.1em 0 .8em; break-before:avoid; }
.exam-head { border:1.5px solid #222; border-radius:6px; padding:.6em 1em; margin-bottom:.8em; text-align:center; }
.exam-head .inst { font-size:1.25em; font-weight:700; }
.exam-head .ex { margin-top:.2em; } .exam-head .ti { font-size:1.15em; font-weight:700; margin-top:.3em; }
.exam-head .tm { display:flex; justify-content:space-between; margin-top:.4em; font-size:.95em; }
.exam-ins { border:1px solid #555; border-radius:4px; padding:.4em .8em; margin-bottom:1em; }
"""


def exam_header(meta):
    e = lambda k: html.escape(meta.get(k, ""))
    parts = ['<div class="exam-head">']
    if meta.get("institute"):
        parts.append(f'<div class="inst">{e("institute")}</div>')
    if meta.get("exam"):
        parts.append(f'<div class="ex">{e("exam")}</div>')
    if meta.get("title"):
        parts.append(f'<div class="ti">{e("title")}</div>')
    if meta.get("time") or meta.get("total"):
        parts.append(f'<div class="tm"><span>{("කාලය: " + e("time")) if meta.get("time") else ""}</span><span>{("මුළු ලකුණු: " + e("total")) if meta.get("total") else ""}</span></div>')
    parts.append("</div>")
    if meta.get("instructions"):
        parts.append(f'<div class="exam-ins"><strong>උපදෙස්:</strong> ✻ {e("instructions")}</div>')
    return "".join(parts)


def blocks_html(blocks, chapter_ids, img_mode="embed", img_map=None):
    out, n = [], 0
    for kind, val in blocks:
        if kind == "h1":
            out.append(f'<h1 id="{chapter_ids[n]}">{inline(val)}</h1>'); n += 1
        elif kind in ("h2", "h3"):
            out.append(f"<{kind}>{inline(val)}</{kind}>")
        elif kind == "p":
            out.append(f"<p>{inline(val)}</p>")
        elif kind == "quote":
            out.append(f"<blockquote>{inline(val)}</blockquote>")
        elif kind == "line":
            cls = "ln opt" if re.match(r"\((\d+|[ivx]+)\)", val) else "ln sub" if re.match(r"\d+\.\d+", val) else "ln"
            out.append(f'<div class="{cls}">{inline(val)}</div>')
        elif kind == "marks":
            out.append(f'<div class="marks">{inline(val)}</div>')
        elif kind == "break":
            out.append('<div class="break">❖</div>')
        elif kind == "pagebreak":
            out.append('<div class="pagebreak"></div>')
        elif kind == "poem":
            st = "".join('<div class="stanza">' + "".join(f"<div>{inline(l)}</div>" for l in s) + "</div>" for s in val)
            out.append(f'<div class="poem">{st}</div>')
        elif kind == "img":
            cap, path = val
            if img_mode == "embed":
                ext = os.path.splitext(path)[1].lower().lstrip(".").replace("jpg", "jpeg")
                src = f"data:image/{ext};base64," + base64.b64encode(open(path, "rb").read()).decode()
            else:
                src = img_map[path]
            c = f"<figcaption>{inline(cap)}</figcaption>" if cap else ""
            out.append(f'<figure><img src="{src}" alt="{html.escape(cap)}"/>{c}</figure>')
    return "\n".join(out)


def front_html(meta, chapters, xhtml=False):
    br = "<br/>" if xhtml else "<br>"
    t, parts = html.escape(meta.get("title", "")), []
    if t:
        parts.append(f'<section class="title-page front"><div class="t">{t}</div>'
                     + (f'<div class="s">{html.escape(meta["subtitle"])}</div>' if meta.get("subtitle") else "")
                     + (f'<div class="a">{html.escape(meta["author"])}</div>' if meta.get("author") else "") + "</section>")
        lines = [f"© {html.escape(meta.get('year') or str(datetime.date.today().year))} {html.escape(meta.get('author', ''))}",
                 "සියලු හිමිකම් ඇවිරිණි."]
        if meta.get("isbn"):
            lines.append("ISBN: " + html.escape(meta["isbn"]))
        if meta.get("publisher"):
            lines.append("ප්‍රකාශනය: " + html.escape(meta["publisher"]))
        parts.append('<section class="copyright front"><p>' + br.join(lines) + "</p></section>")
    if meta.get("dedication"):
        parts.append(f'<section class="dedication front">{html.escape(meta["dedication"])}</section>')
    if len(chapters) > 1:
        items = "".join(f'<li><a href="#{cid}">{inline(c)}</a></li>' for cid, c in chapters)
        parts.append(f'<section class="toc front"><h2>පටුන</h2><ol>{items}</ol></section>')
    return "\n".join(parts)


def build_html(meta, blocks, paged=True):
    chapters = [(f"ch{i+1}", v) for i, (k, v) in enumerate(b for b in blocks if b[0] == "h1")]
    ids = [c[0] for c in chapters]
    return f"""<!DOCTYPE html>
<html lang="si"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(meta.get('title', 'පොත'))}</title>
<style>{css(meta, paged=paged)}</style></head><body>
{exam_header(meta) if meta.get("layout") == "exam" else front_html(meta, chapters)}
<main>{blocks_html(blocks, ids)}</main>
</body></html>"""


def find_chrome():
    cands = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    return None


def build_pdf(html_text, out_pdf):
    chrome = find_chrome()
    if not chrome:
        return "no Chrome/Chromium/Edge found: open the .html file in a browser and Print → Save as PDF"
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "book.html")
        open(src, "w", encoding="utf-8").write(html_text)
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
               f"--user-data-dir={os.path.join(td, 'profile')}",
               f"--print-to-pdf={os.path.abspath(out_pdf)}", "file://" + src]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if not os.path.exists(out_pdf):
            return "Chrome failed: " + (r.stderr or r.stdout)[-400:]
    return None

# ---------------------------------------------------------------- EPUB

def build_epub(meta, blocks, out):
    L = LAYOUTS.get(meta.get("layout", "novel"), LAYOUTS["novel"])
    family, reg, bold = FONT_FILES[meta.get("font") or L["font"]]
    title = meta.get("title", "පොත")
    uid = "urn:uuid:" + str(uuid.uuid4())
    # split into chapter files at each h1
    chunks, cur = [], []
    for b in blocks:
        if b[0] == "h1" and cur:
            chunks.append(cur); cur = []
        cur.append(b)
    if cur:
        chunks.append(cur)
    imgs = {}
    for b in blocks:
        if b[0] == "img":
            p = b[1][1]
            imgs[p] = f"images/img{len(imgs)+1}{os.path.splitext(p)[1].lower()}"
    style = css(meta, embed=False, rel="../fonts/", paged=False).replace("break-before:page;", "")
    def page(body, t):
        return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="si" xml:lang="si">
<head><meta charset="utf-8"/><title>{html.escape(t)}</title><link rel="stylesheet" href="../style.css"/></head>
<body>{body}</body></html>"""
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>""")
        z.writestr("OEBPS/style.css", style, compress_type=zipfile.ZIP_DEFLATED)
        for f in (reg, bold):
            z.write(os.path.join(FONTS, f), f"OEBPS/fonts/{f}", compress_type=zipfile.ZIP_DEFLATED)
        for p, name in imgs.items():
            z.write(p, "OEBPS/" + name, compress_type=zipfile.ZIP_DEFLATED)
        img_map = {p: "../" + n for p, n in imgs.items()}
        manifest, spine, nav = [], [], []
        front = front_html(meta, [], xhtml=True).replace(' front"', '"')
        if front:
            z.writestr("OEBPS/text/front.xhtml", page(front, title), compress_type=zipfile.ZIP_DEFLATED)
            manifest.append('<item id="front" href="text/front.xhtml" media-type="application/xhtml+xml"/>')
            spine.append('<itemref idref="front"/>')
        for i, ch in enumerate(chunks, 1):
            heads = [v for k, v in ch if k == "h1"]
            ids = [f"ch{i}"] * len(heads)
            body = blocks_html(ch, ids, img_mode="file", img_map=img_map)
            z.writestr(f"OEBPS/text/ch{i}.xhtml", page(body, heads[0] if heads else title), compress_type=zipfile.ZIP_DEFLATED)
            manifest.append(f'<item id="ch{i}" href="text/ch{i}.xhtml" media-type="application/xhtml+xml"/>')
            spine.append(f'<itemref idref="ch{i}"/>')
            nav.append(f'<li><a href="text/ch{i}.xhtml">{html.escape(heads[0] if heads else title)}</a></li>')
        z.writestr("OEBPS/nav.xhtml", f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="si" xml:lang="si">
<head><meta charset="utf-8"/><title>පටුන</title></head><body><nav epub:type="toc" id="toc"><h1>පටුන</h1><ol>{''.join(nav)}</ol></nav></body></html>""")
        for f in (reg, bold):
            manifest.append(f'<item id="{f[:-4]}" href="fonts/{f}" media-type="font/ttf"/>')
        for p, name in imgs.items():
            mt = "image/jpeg" if name.endswith((".jpg", ".jpeg")) else "image/png"
            manifest.append(f'<item id="{os.path.basename(name).split(".")[0]}" href="{name}" media-type="{mt}"/>')
        now = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        z.writestr("OEBPS/content.opf", f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="si">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bookid">{uid}</dc:identifier>
<dc:title>{html.escape(title)}</dc:title><dc:creator>{html.escape(meta.get('author', ''))}</dc:creator>
<dc:language>si</dc:language><meta property="dcterms:modified">{now}</meta></metadata>
<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="css" href="style.css" media-type="text/css"/>{''.join(manifest)}</manifest>
<spine>{''.join(spine)}</spine></package>""")

# ---------------------------------------------------------------- DOCX

def build_docx(meta, blocks, out):
    L = LAYOUTS.get(meta.get("layout", "novel"), LAYOUTS["novel"])
    family = FONT_FILES[meta.get("font") or L["font"]][0]
    half = int(L["pt"] * 2)
    line = int(240 * L["lh"])
    w_mm, h_mm = (float(x[:-2]) for x in SIZES[meta.get("size") or L["size"]])
    tw = lambda mm: int(mm / 25.4 * 1440)
    esc = lambda s: html.escape(s, quote=False)

    def runs(text):
        out = []
        for part in re.split(r"(\*\*.+?\*\*|\*[^*]+?\*)", text):
            if not part:
                continue
            rpr = ""
            if part.startswith("**") and part.endswith("**"):
                part, rpr = part[2:-2], "<w:b/><w:bCs/>"
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                part, rpr = part[1:-1], "<w:i/><w:iCs/>"
            out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{esc(part)}</w:t></w:r>')
        return "".join(out)

    def p(text, style=None, extra=""):
        ps = f'<w:pStyle w:val="{style}"/>' if style else ""
        return f"<w:p><w:pPr>{ps}{extra}</w:pPr>{runs(text)}</w:p>"

    body = []
    if meta.get("layout") == "exam":
        for k, st in (("institute", "ExamHead"), ("exam", "ExamSub"), ("title", "ExamHead")):
            if meta.get(k):
                body.append(p(meta[k], st))
        tl = " ".join(x for x in (("කාලය: " + meta["time"]) if meta.get("time") else "", ("මුළු ලකුණු: " + meta["total"]) if meta.get("total") else "") if x)
        if tl:
            body.append(p(tl, "ExamSub"))
        if meta.get("instructions"):
            body.append(p("උපදෙස්: ✻ " + meta["instructions"], "FirstPara"))
    elif meta.get("title"):
        body.append(p(meta["title"], "Title"))
        if meta.get("subtitle"):
            body.append(p(meta["subtitle"], "Subtitle"))
        if meta.get("author"):
            body.append(p(meta["author"], "Subtitle"))
        yr = meta.get("year") or str(datetime.date.today().year)
        body.append(p(f"© {yr} {meta.get('author', '')}. සියලු හිමිකම් ඇවිරිණි." + (f"  ISBN: {meta['isbn']}" if meta.get("isbn") else ""),
                      "Small", '<w:pageBreakBefore/>'))
    if meta.get("dedication"):
        body.append(p(meta["dedication"], "Dedication", '<w:pageBreakBefore/>'))
    first_after_head = True
    for kind, val in blocks:
        if kind == "h1":
            body.append(p(val, "Heading1")); first_after_head = True; continue
        if kind in ("h2", "h3"):
            body.append(p(val, "Heading2" if kind == "h2" else "Heading3")); first_after_head = True; continue
        if kind == "p":
            body.append(p(val, "FirstPara" if first_after_head else None)); first_after_head = False
        elif kind == "quote":
            body.append(p(val, "Quote"))
        elif kind == "line":
            body.append(p(val, "FirstPara"))
        elif kind == "marks":
            body.append(p(val, "Marks"))
        elif kind == "break":
            body.append(p("❖", "Break")); first_after_head = True
        elif kind == "pagebreak":
            body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
        elif kind == "poem":
            for s in val:
                for j, l in enumerate(s):
                    body.append(p(l, "Poem", '<w:spacing w:after="240"/>' if j == len(s) - 1 else ""))
        elif kind == "img":
            body.append(p(f"[{val[0] or 'රූපය'}: {os.path.basename(val[1])}]", "Break"))
    sect = (f'<w:sectPr><w:pgSz w:w="{tw(w_mm)}" w:h="{tw(h_mm)}"/>'
            f'<w:pgMar w:top="{tw(18)}" w:right="{tw(16)}" w:bottom="{tw(20)}" w:left="{tw(16)}" w:header="400" w:footer="400" w:gutter="0"/></w:sectPr>')
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
           + "".join(body) + sect + "</w:body></w:document>")
    rf = f'<w:rFonts w:ascii="{family}" w:hAnsi="{family}" w:cs="{family}" w:eastAsia="{family}"/>'
    def style(sid, name, ppr="", rpr="", based="Normal"):
        b = f'<w:basedOn w:val="{based}"/>' if based else ""
        return f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/>{b}<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>'
    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
              f'<w:docDefaults><w:rPrDefault><w:rPr>{rf}<w:sz w:val="{half}"/><w:szCs w:val="{half}"/><w:lang w:val="si-LK" w:bidi="si-LK"/></w:rPr></w:rPrDefault>'
              f'<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="{line}" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
              + style("Normal", "Normal", '<w:ind w:firstLine="400"/>', "", None)
              + style("FirstPara", "First Paragraph", '<w:ind w:firstLine="0"/>')
              + style("Title", "Title", '<w:jc w:val="center"/><w:spacing w:before="2400" w:after="240"/><w:ind w:firstLine="0"/>', f'<w:b/><w:bCs/><w:sz w:val="{half*2}"/><w:szCs w:val="{half*2}"/>')
              + style("Subtitle", "Subtitle", '<w:jc w:val="center"/><w:spacing w:after="240"/><w:ind w:firstLine="0"/>', f'<w:sz w:val="{int(half*1.25)}"/><w:szCs w:val="{int(half*1.25)}"/>')
              + style("Small", "Small", '<w:ind w:firstLine="0"/><w:spacing w:before="4000"/>', '<w:sz w:val="18"/><w:szCs w:val="18"/>')
              + style("Dedication", "Dedication", '<w:jc w:val="center"/><w:spacing w:before="3000"/><w:ind w:firstLine="0"/>', '<w:i/><w:iCs/>')
              + style("Heading1", "heading 1", '<w:pageBreakBefore/><w:keepNext/><w:jc w:val="center"/><w:spacing w:before="1200" w:after="600"/><w:ind w:firstLine="0"/><w:outlineLvl w:val="0"/>', f'<w:b/><w:bCs/><w:sz w:val="{int(half*1.55)}"/><w:szCs w:val="{int(half*1.55)}"/>')
              + style("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="360" w:after="160"/><w:ind w:firstLine="0"/><w:outlineLvl w:val="1"/>', f'<w:b/><w:bCs/><w:sz w:val="{int(half*1.2)}"/><w:szCs w:val="{int(half*1.2)}"/>')
              + style("Heading3", "heading 3", '<w:keepNext/><w:spacing w:before="240" w:after="120"/><w:ind w:firstLine="0"/><w:outlineLvl w:val="2"/>', '<w:b/><w:bCs/>')
              + style("Quote", "Quote", '<w:ind w:left="600" w:right="600" w:firstLine="0"/><w:spacing w:before="120" w:after="120"/>', '<w:i/><w:iCs/>')
              + style("Break", "Scene Break", '<w:jc w:val="center"/><w:spacing w:before="200" w:after="200"/><w:ind w:firstLine="0"/>')
              + style("Marks", "Marks", '<w:jc w:val="right"/><w:ind w:firstLine="0"/><w:spacing w:after="160"/>', '<w:b/><w:bCs/>')
              + style("ExamHead", "Exam Heading", '<w:jc w:val="center"/><w:ind w:firstLine="0"/>', f'<w:b/><w:bCs/><w:sz w:val="{int(half*1.25)}"/><w:szCs w:val="{int(half*1.25)}"/>')
              + style("ExamSub", "Exam Subheading", '<w:jc w:val="center"/><w:ind w:firstLine="0"/>')
              + style("Poem", "Poem", '<w:jc w:val="center"/><w:ind w:firstLine="0"/><w:keepLines/>')
              + "</w:styles>")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>')
        z.writestr("word/_rels/document.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        z.writestr("docProps/core.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{esc(meta.get("title", ""))}</dc:title><dc:creator>{esc(meta.get("author", ""))}</dc:creator><dc:language>si-LK</dc:language></cp:coreProperties>')
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", styles)

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--out", required=True, help="output path without extension")
    ap.add_argument("--formats", default="pdf,docx,epub,html")
    ap.add_argument("--layout", choices=list(LAYOUTS))
    ap.add_argument("--font", choices=list(FONT_FILES))
    ap.add_argument("--size", choices=list(SIZES))
    for k in ("title", "subtitle", "author", "year", "dedication", "isbn", "publisher"):
        ap.add_argument("--" + k)
    a = ap.parse_args()

    sys.path.insert(0, HERE)
    from sinhala_tools import normalize

    meta, blocks, parts = {}, [], []
    for i, (path, text) in enumerate(read_sources(a.source)):
        m, body = split_meta(normalize(text))
        if i == 0:
            meta.update(m)
        parts.append((path, body))
    for k in ("layout", "font", "size", "title", "subtitle", "author", "year", "dedication", "isbn", "publisher"):
        if getattr(a, k):
            meta[k] = getattr(a, k)
    meta.setdefault("layout", "novel")
    for path, body in parts:
        blocks += parse(body, os.path.dirname(os.path.abspath(path)), lines_mode=meta["layout"] == "exam")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    fmts = [f.strip() for f in a.formats.split(",") if f.strip()]
    made, notes = [], []
    if "html" in fmts:
        open(a.out + ".html", "w", encoding="utf-8").write(build_html(meta, blocks, paged=False)); made.append(a.out + ".html")
    if "pdf" in fmts:
        err = build_pdf(build_html(meta, blocks, paged=True), a.out + ".pdf")
        if err:
            notes.append("PDF: " + err)
            if "html" not in fmts:
                open(a.out + ".html", "w", encoding="utf-8").write(build_html(meta, blocks, paged=True)); made.append(a.out + ".html")
        else:
            made.append(a.out + ".pdf")
    if "epub" in fmts:
        build_epub(meta, blocks, a.out + ".epub"); made.append(a.out + ".epub")
    if "docx" in fmts:
        build_docx(meta, blocks, a.out + ".docx"); made.append(a.out + ".docx")
    print("Built:\n  " + "\n  ".join(made))
    for n in notes:
        print("Note:", n)


if __name__ == "__main__":
    main()
