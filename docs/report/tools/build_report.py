#!/usr/bin/env python3
"""Builds the UniSIMS mini project report as DOCX and PDF.

    python build_report.py            # writes ../<name>.docx and ../<name>.pdf

Requirements: python-docx, pygments, pypdf (pip) and, for the PDF, Node.js
with puppeteer-core + @sparticuz/chromium + @fontsource/{tinos,cousine,arimo}
installed in RENDER_DIR (default /tmp/shot).
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from pygments import lex
from pygments.lexers import PhpLexer, get_lexer_by_name
from pygments.token import Comment, Keyword, Literal, Name, Operator, String, Number
from pypdf import PdfReader, PdfWriter

sys.path.insert(0, os.path.dirname(__file__))
import content as C  # noqa: E402

OUT_NAME = f'Mini_Project_Report_{C.REGNO}_{C.STUDENT.replace(" ", "_")}'
RENDER_DIR = os.environ.get('RENDER_DIR', '/tmp/shot')
WORK = os.path.join(RENDER_DIR, 'report_build')
FONTS = os.path.join(RENDER_DIR, 'node_modules', '@fontsource')
TEXT_W_MM = 153  # A4 210 mm - 32 mm left - 25 mm right
NAVY = '16408A'
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv']


# =====================================================================
#  Common helpers
# =====================================================================
def inline_parts(text):
    """Split '**bold** and `code`' markup into (text, kind) parts."""
    parts = []
    for tok in re.split(r'(\*\*.+?\*\*|`[^`]+`)', text):
        if not tok:
            continue
        if tok.startswith('**'):
            parts.append((tok[2:-2], 'b'))
        elif tok.startswith('`'):
            parts.append((tok[1:-1], 'code'))
        else:
            parts.append((tok, ''))
    return parts


STYLE_MAP = [
    (Comment.Preproc, ('8B1A1A', True, False)),
    (Comment, ('3D7A3D', False, True)),
    (String.Doc, ('3D7A3D', False, True)),
    (Keyword, ('1F3FA6', True, False)),
    (Operator.Word, ('1F3FA6', True, False)),
    (Name.Tag, ('8B1A1A', False, False)),
    (Name.Attribute, ('B4540A', False, False)),
    (Name.Variable, ('0E6B78', False, False)),
    (Name.Function, ('795E26', False, False)),
    (Name.Builtin, ('795E26', False, False)),
    (Name.Class, ('267F99', False, False)),
    (Name.Constant, ('0E6B78', False, False)),
    (String, ('A31515', False, False)),
    (Number, ('098658', False, False)),
    (Literal, ('A31515', False, False)),
]


def token_style(ttype):
    for base, style in STYLE_MAP:
        if ttype in base:
            return style
    return None


def highlight(lang, text):
    """Return a list of lines; each line is a list of (text, style) pairs."""
    if lang == 'text':
        return [[(line, None)] for line in text.split('\n')]
    lexer = PhpLexer(startinline=True) if lang == 'php' else get_lexer_by_name(lang)
    lexer.stripnl = False
    lexer.ensurenl = False
    lines, cur = [], []
    for ttype, value in lex(text, lexer):
        style = token_style(ttype)
        chunks = value.split('\n')
        for k, chunk in enumerate(chunks):
            if k:
                lines.append(cur)
                cur = []
            if chunk:
                cur.append((chunk, style))
    lines.append(cur)
    while lines and not lines[-1]:
        lines.pop()
    return lines


def image_size_mm(path, max_h_mm):
    from PIL import Image
    w, h = Image.open(path).size
    width = TEXT_W_MM
    if width * h / w > max_h_mm:
        width = max_h_mm * w / h
    return width


def numbered(blocks):
    """Attach figure / table numbers and heading ids to the blocks."""
    out, chap, fig, tab, hid = [], None, 0, 0, 0
    for b in blocks:
        kind = b[0]
        if kind == 'chapter':
            chap, fig, tab = b[1], 0, 0
        if kind in ('chapter', 'front', 'h2'):
            hid += 1
            out.append((b, {'id': f'h{hid}'}))
        elif kind == 'fig':
            fig += 1
            out.append((b, {'id': f'f{chap}_{fig}', 'label': f'Figure {chap}.{fig}'}))
        elif kind == 'table':
            tab += 1
            out.append((b, {'id': f't{chap}_{tab}', 'label': f'Table {chap}.{tab}'}))
        else:
            out.append((b, {}))
    return out


def toc_entries(items):
    toc, lof, lot = [], [], []
    for b, meta in items:
        if b[0] == 'front':
            toc.append((1, b[1], meta['id']))
        elif b[0] == 'chapter':
            label = f'CHAPTER {b[1]}  ' if b[1] and len(b) < 4 else (f'{b[3]} {b[1]}  ' if b[1] else '')
            toc.append((1, label + b[2], meta['id']))
        elif b[0] == 'h2':
            toc.append((2, b[1], meta['id']))
        elif b[0] == 'fig':
            lof.append((meta['label'], b[2], meta['id']))
        elif b[0] == 'table':
            lot.append((meta['label'], b[1], meta['id']))
    return toc, lof, lot


# =====================================================================
#  HTML / PDF
# =====================================================================
def font_face():
    def ff(family, pkg, weight, style):
        return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
                f"src:url(file://{FONTS}/{pkg}/files/{pkg}-latin-{weight}-{style}.woff2) format('woff2');}}"
                f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};unicode-range:U+0100-024F,U+1E00-1EFF;"
                f"src:url(file://{FONTS}/{pkg}/files/{pkg}-latin-ext-{weight}-{style}.woff2) format('woff2');}}")
    out = []
    for w in (400, 700):
        for s in ('normal', 'italic'):
            out.append(ff('Tinos', 'tinos', w, s))
            out.append(ff('Cousine', 'cousine', w, s))
        out.append(ff('Arimo', 'arimo', w, 'normal'))
    return '\n'.join(out)


CSS = """
@page { size: A4; margin: 25mm 25mm 22mm 32mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: 'Tinos', serif; font-size: 12pt; line-height: 1.5; color: #000; }
p { margin: 0 0 8pt; text-align: justify; }
code { font-family: 'Cousine', monospace; font-size: 10pt; }
.mk { position: absolute; font-size: 3px; color: #fff; left: 0; }
.chapter { break-before: page; }
.chap-label { text-align: center; font-weight: 700; font-size: 14pt; letter-spacing: 1px; margin: 0 0 4pt; position: relative; }
h1 { text-align: center; font-size: 16pt; margin: 0 0 18pt; position: relative; }
h1.front { break-before: page; }
h1.front:first-child { break-before: auto; }
h2 { font-size: 13.5pt; margin: 14pt 0 6pt; break-after: avoid; position: relative; }
ul, ol { margin: 0 0 8pt; padding-left: 22pt; }
li { margin-bottom: 3pt; text-align: justify; }
figure { margin: 10pt 0 12pt; text-align: center; break-inside: avoid; position: relative; }
figure img { display: block; margin: 0 auto; }
figure img.shot { border: 0.6pt solid #9aa7ba; }
figcaption { font-size: 11pt; font-weight: 700; margin-top: 6pt; }
.note { font-size: 11pt; text-align: justify; margin: 5pt 0 0; color: #222; line-height: 1.4; }
.tcap { text-align: center; font-weight: 700; font-size: 11pt; margin: 10pt 0 5pt; break-after: avoid; position: relative; }
table.data { width: 100%; border-collapse: collapse; font-size: 10.5pt; line-height: 1.3; margin-bottom: 12pt; }
table.data th, table.data td { border: 0.8pt solid #444; padding: 4pt 6pt; vertical-align: top; text-align: left; }
table.data th { background: #dbe5f4; }
table.data tr { break-inside: avoid; }
.codebox { margin: 4pt 0 12pt; border: 0.6pt solid #c3ccda; border-left: 3pt solid #16408a; background: #f6f8fb; }
.codebox .ttl { font-family: 'Arimo', sans-serif; font-size: 8.5pt; font-weight: 700; color: #16408a; padding: 3pt 6pt; border-bottom: 0.6pt solid #c3ccda; background: #e8eef8; break-after: avoid; }
.code { font-family: 'Cousine', monospace; font-size: 8pt; line-height: 1.32; padding: 4pt 6pt; }
.cl { white-space: pre-wrap; overflow-wrap: anywhere; padding-left: 3.6em; text-indent: -3.6em; }
.cl .n { display: inline-block; width: 3em; margin-right: 0.6em; text-align: right; color: #8a94a6; text-indent: 0; }
.cl.nolines { padding-left: 0; text-indent: 0; }
.sig { margin-top: 48pt; display: flex; justify-content: space-between; }
.sig .right { text-align: right; }
.right { text-align: right; margin-top: 30pt; }
.toc { width: 100%; border-collapse: collapse; font-size: 11.5pt; line-height: 1.3; }
.toc td { padding: 1.8pt 0; vertical-align: bottom; }
.toc td.pg { text-align: right; width: 12mm; }
.toc .l1 td { font-weight: 700; padding-top: 7pt; }
.toc .l2 td.t { padding-left: 10mm; }
.toc .lbl { display: inline-block; width: 26mm; }
.dots { display: flex; align-items: baseline; }
.dots .fill { flex: 1; border-bottom: 1pt dotted #555; margin: 0 4pt 3pt; }
"""


def html_inline(text):
    out = []
    for t, kind in inline_parts(text):
        t = html.escape(t)
        if kind == 'b':
            out.append(f'<strong>{t}</strong>')
        elif kind == 'code':
            out.append(f'<code>{t}</code>')
        else:
            out.append(t)
    return ''.join(out).replace('\n', '<br>')


def html_code(lang, text, opts):
    lines = highlight(lang, text)
    start = opts.get('start')
    rows = []
    for i, line in enumerate(lines):
        spans = []
        for t, st in line:
            t = html.escape(t)
            if st:
                color, bold, italic = st
                css = f'color:#{color};' + ('font-weight:700;' if bold else '') + ('font-style:italic;' if italic else '')
                spans.append(f'<span style="{css}">{t}</span>')
            else:
                spans.append(t)
        body = ''.join(spans) or ' '
        if start:
            rows.append(f'<div class="cl"><span class="n">{start + i}</span>{body}</div>')
        else:
            rows.append(f'<div class="cl nolines">{body}</div>')
    title = f'<div class="ttl">{html.escape(opts["title"])}</div>' if opts.get('title') else ''
    return f'<div class="codebox">{title}<div class="code">{"".join(rows)}</div></div>'


def mk(meta, markers):
    return f'<span class="mk">@@{meta["id"]}@@</span>' if markers and meta.get('id') else ''


def page_doc(body):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{font_face()}{CSS}</style></head><body>{body}</body></html>'


def html_title():
    return page_doc(f"""
<style>
@page {{ margin: 0; }}
.tp {{ width: 210mm; height: 297mm; padding: 14mm; }}
.frame {{ height: 100%; border: 3pt double #16408a; padding: 18mm 16mm; text-align: center; display: flex; flex-direction: column; align-items: center; }}
.kicker {{ font-size: 15pt; font-weight: 700; letter-spacing: 2px; }}
.on {{ font-size: 13pt; font-style: italic; margin: 6pt 0; }}
.ttl {{ font-size: 22pt; font-weight: 700; color: #16408a; line-height: 1.3; margin: 6pt 0 20pt; }}
.sub {{ font-size: 12.5pt; line-height: 1.5; margin-bottom: 4pt; }}
.deg {{ font-size: 14pt; font-weight: 700; margin-bottom: 26pt; }}
.lbl {{ font-size: 13pt; font-style: italic; margin: 8pt 0 8pt; }}
table.det {{ border-collapse: collapse; font-size: 14pt; margin: 0 auto 24pt; }}
table.det td {{ padding: 5pt 10pt; text-align: left; }}
table.det td.k {{ font-weight: 700; }}
.guide {{ font-size: 16pt; font-weight: 700; }}
.spacer {{ flex: 1; }}
.month {{ font-size: 13pt; font-weight: 700; letter-spacing: 1px; }}
.sys {{ font-family: 'Arimo', sans-serif; font-size: 10pt; color: #16408a; letter-spacing: 3px; margin-bottom: 18pt; }}
</style>
<div class="tp"><div class="frame">
  <div class="kicker">A MINI PROJECT REPORT</div>
  <div class="on">on</div>
  <div class="ttl">{C.TITLE.upper()}</div>
  <div class="sub">Submitted in partial fulfilment of the requirements of the Mini Project for the degree of</div>
  <div class="deg">BACHELOR OF COMPUTER APPLICATIONS</div>
  <div class="lbl">Submitted by</div>
  <table class="det">
    <tr><td class="k">Class</td><td>:</td><td>{C.CLASS}</td></tr>
    <tr><td class="k">Name</td><td>:</td><td>{C.STUDENT}</td></tr>
    <tr><td class="k">Register Number</td><td>:</td><td>{C.REGNO}</td></tr>
  </table>
  <div class="lbl">Guided by</div>
  <div class="guide">{C.GUIDE}</div>
  <div class="spacer"></div>
  <div class="month">{C.MONTH.upper()}</div>
</div></div>""")


def html_list_page(title, rows, kind, pages):
    out = [f'<h1 class="front">{title}</h1><table class="toc">']
    for row in rows:
        if kind == 'toc':
            level, text, hid = row
            cls = 'l1' if level == 1 else 'l2'
            out.append(f'<tr class="{cls}"><td class="t"><div class="dots"><span>{html.escape(text)}</span>'
                       f'<span class="fill"></span></div></td><td class="pg">{pages.get(hid, "00")}</td></tr>')
        else:
            label, text, hid = row
            out.append(f'<tr><td class="t"><div class="dots"><span><span class="lbl">{label}</span>{html.escape(text)}</span>'
                       f'<span class="fill"></span></div></td><td class="pg">{pages.get(hid, "00")}</td></tr>')
    out.append('</table>')
    return ''.join(out)


def html_blocks(items, markers, pages=None):
    """markers = (with_markers, 'front' | 'body')."""
    toc, lof, lot = toc_entries(items)
    out = []
    body_started = False
    for b, meta in items:
        kind = b[0]
        if kind == 'chapter':
            body_started = True
        if (markers[1] == 'body') != body_started:
            continue
        m = mk(meta, markers[0])
        if kind == 'front':
            out.append(f'<h1 class="front">{m}{b[1]}</h1>')
        elif kind == 'toc':
            out.append(html_list_page('TABLE OF CONTENTS', toc, 'toc', pages or {}))
        elif kind == 'lof':
            out.append(html_list_page('LIST OF FIGURES', lof, 'lof', pages or {}))
        elif kind == 'lot':
            out.append(html_list_page('LIST OF TABLES', lot, 'lot', pages or {}))
        elif kind == 'chapter':
            label = (f'{b[3]} {b[1]}' if len(b) > 3 else f'CHAPTER {b[1]}') if b[1] else ''
            out.append('<div class="chapter">' + (f'<div class="chap-label">{label}</div>' if label else '') +
                       f'<h1>{m}{b[2]}</h1></div>')
        elif kind == 'h2':
            out.append(f'<h2>{m}{html.escape(b[1])}</h2>')
        elif kind == 'p':
            out.append(f'<p>{html_inline(b[1])}</p>')
        elif kind == 'right':
            out.append(f'<p class="right">{html_inline(b[1])}</p>')
        elif kind in ('ul', 'ol'):
            out.append(f'<{kind}>' + ''.join(f'<li>{html_inline(x)}</li>' for x in b[1]) + f'</{kind}>')
        elif kind == 'table':
            _, caption, headers, rows, widths = b
            tot = sum(widths)
            cols = ''.join(f'<col style="width:{w / tot * 100:.1f}%">' for w in widths)
            head = ''.join(f'<th>{html.escape(h)}</th>' for h in headers)
            body = ''.join('<tr>' + ''.join(f'<td>{html_inline(c)}</td>' for c in r) + '</tr>' for r in rows)
            out.append(f'<div class="tcap">{m}{meta["label"]}: {html.escape(caption)}</div>'
                       f'<table class="data"><colgroup>{cols}</colgroup><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>')
        elif kind == 'fig':
            path, caption, max_h = b[1], b[2], b[3]
            note = b[4] if len(b) > 4 else ''
            w = image_size_mm(path, max_h)
            cls = 'shot' if '/screenshots/' in path else ''
            note_html = f'<p class="note">{html_inline(note)}</p>' if note else ''
            out.append(f'<figure>{m}<img class="{cls}" src="file://{path}" style="width:{w:.1f}mm">'
                       f'<figcaption>{meta["label"]}: {html.escape(caption)}</figcaption>{note_html}</figure>')
        elif kind == 'code':
            out.append(html_code(b[1], b[2], b[3]))
        elif kind == 'sig':
            left = ''.join(f'<div>{k}: ____________________</div>' for k, _ in b[1])
            right = ''.join(f'<div>{"<strong>" + v + "</strong>" if i == 0 else v}</div>' for i, v in enumerate(b[2]))
            out.append(f'<div class="sig"><div>{left}</div><div class="right" style="margin-top:0">'
                       f'<div>____________________</div><div>Signature of the Student</div>{right}</div></div>')
    return page_doc(''.join(out))


RENDER_JS = r"""
import chromium from '@sparticuz/chromium';
import puppeteer from 'puppeteer-core';
const jobs = process.argv.slice(2);
const browser = await puppeteer.launch({ args: [...chromium.args, '--allow-file-access-from-files'], executablePath: await chromium.executablePath(), headless: true });
const page = await browser.newPage();
for (let i = 0; i < jobs.length; i += 2) {
  await page.goto('file://' + jobs[i], { waitUntil: 'load', timeout: 120000 });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: jobs[i + 1], preferCSSPageSize: true, printBackground: true, timeout: 300000 });
  console.log('pdf', jobs[i + 1]);
}
await browser.close();
"""


def render(pairs):
    """pairs: list of (html_string, pdf_path)."""
    script = os.path.join(RENDER_DIR, 'render_pdf.mjs')
    with open(script, 'w') as fh:
        fh.write(RENDER_JS)
    args = []
    for i, (doc, pdf) in enumerate(pairs):
        src = pdf[:-4] + '.html'
        with open(src, 'w', encoding='utf-8') as fh:
            fh.write(doc)
        args += [src, pdf]
    env = dict(os.environ, AWS_EXECUTION_ENV='AWS_Lambda_nodejs22.x')
    subprocess.run(['node', script, *args], cwd=RENDER_DIR, env=env, check=True)


def marker_pages(pdf):
    found = {}
    for i, page in enumerate(PdfReader(pdf).pages):
        text = re.sub(r'\s+', '', page.extract_text() or '')
        for hid in re.findall(r'@@([A-Za-z0-9_]+)@@', text):
            found.setdefault(hid, i)
    return found


def overlay_html(n, kind, start_num, chapter_starts, header_text):
    pages = []
    for i in range(n):
        num = ROMAN[start_num + i - 1] if kind == 'front' else str(start_num + i)
        head = ''
        if kind == 'body' and i not in chapter_starts:
            head = f'<div class="hd"><span>{html.escape(header_text)}</span><span>{C.SHORT}</span></div>'
        pages.append(f'<div class="pg">{head}<div class="ft">{num}</div></div>')
    return page_doc("""<style>@page{margin:0} .pg{width:210mm;height:297mm;position:relative;break-after:page;overflow:hidden}
.hd{position:absolute;top:12mm;left:32mm;right:25mm;display:flex;justify-content:space-between;font-size:9.5pt;font-style:italic;color:#333;border-bottom:0.6pt solid #16408a;padding-bottom:2pt}
.ft{position:absolute;bottom:11mm;left:32mm;right:25mm;text-align:center;font-size:11pt}</style>""" + ''.join(pages))


def build_pdf(items, out_pdf):
    os.makedirs(WORK, exist_ok=True)
    p = lambda name: os.path.join(WORK, name)  # noqa: E731
    # Pass 1: body with markers -> page of every heading / figure / table.
    render([(html_blocks(items, (True, 'body')), p('body_mk.pdf'))])
    body_map = {k: v + 1 for k, v in marker_pages(p('body_mk.pdf')).items()}
    chapter_ids = [meta['id'] for b, meta in items if b[0] == 'chapter']
    chapter_starts = {body_map[c] - 1 for c in chapter_ids if c in body_map}
    # Pass 2: front matter (twice: second time with its own roman numbers).
    render([(html_blocks(items, (True, 'front'), body_map), p('front_mk.pdf'))])
    front_map = {k: ROMAN[v] for k, v in marker_pages(p('front_mk.pdf')).items()}
    pages = {**body_map, **front_map}
    render([(html_blocks(items, (False, 'front'), pages), p('front.pdf')),
            (html_blocks(items, (False, 'body'), pages), p('body.pdf')),
            (html_title(), p('title.pdf'))])
    nf, nb = len(PdfReader(p('front.pdf')).pages), len(PdfReader(p('body.pdf')).pages)
    render([(overlay_html(nf, 'front', 1, set(), ''), p('ov_front.pdf')),
            (overlay_html(nb, 'body', 1, chapter_starts, C.TITLE), p('ov_body.pdf'))])

    writer = PdfWriter()
    for src, ov in (('title.pdf', None), ('front.pdf', 'ov_front.pdf'), ('body.pdf', 'ov_body.pdf')):
        reader = PdfReader(p(src))
        ovr = PdfReader(p(ov)) if ov else None
        for i, page in enumerate(reader.pages):
            added = writer.add_page(page)
            if ovr:
                added.merge_page(ovr.pages[i])
    # Bookmarks (PDF outline)
    toc, _, _ = toc_entries(items)
    front_ids = {meta['id'] for b, meta in items if b[0] == 'front'}
    fm = marker_pages(p('front_mk.pdf'))
    parent = None
    writer.add_outline_item(title='Title Page', page_number=0)
    for level, text, hid in toc:
        if hid in front_ids or hid in fm:
            idx = 1 + fm.get(hid, 0)
        else:
            idx = 1 + nf + body_map.get(hid, 1) - 1
        if level == 1:
            parent = writer.add_outline_item(title=text, page_number=idx)
        else:
            writer.add_outline_item(title=text, page_number=idx, parent=parent)
    writer.add_metadata({'/Title': f'{C.TITLE} - Mini Project Report', '/Author': f'{C.STUDENT} ({C.REGNO})',
                         '/Subject': f'BCA Mini Project - {C.CLASS} - Guided by {C.GUIDE}'})
    writer.page_mode = '/UseOutlines'
    with open(out_pdf, 'wb') as fh:
        writer.write(fh)
    json.dump(pages, open(p('pages.json'), 'w'), indent=1)
    return pages, nf + nb + 1


# =====================================================================
#  DOCX
# =====================================================================
def set_cell_shading(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tc_pr.append(shd)


PPR_AFTER_BDR = ('w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku', 'w:wordWrap', 'w:overflowPunct',
                 'w:topLinePunct', 'w:autoSpaceDE', 'w:autoSpaceDN', 'w:bidi', 'w:adjustRightInd', 'w:snapToGrid',
                 'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:mirrorIndents', 'w:suppressOverlap', 'w:jc',
                 'w:textDirection', 'w:textAlignment', 'w:textboxTightWrap', 'w:outlineLvl', 'w:divId', 'w:cnfStyle',
                 'w:rPr', 'w:sectPr', 'w:pPrChange')
SECT_AFTER_PGNUM = ('w:cols', 'w:formProt', 'w:vAlign', 'w:noEndnote', 'w:titlePg', 'w:textDirection', 'w:bidi',
                    'w:rtlGutter', 'w:docGrid', 'w:printerSettings', 'w:sectPrChange')


def para_shading_border(p, fill='F6F8FB', left=NAVY):
    p_pr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    for side, sz, color in (('top', 4, 'C3CCDA'), ('left', 18, left), ('bottom', 4, 'C3CCDA'), ('right', 4, 'C3CCDA')):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '4')
        el.set(qn('w:color'), color)
        bdr.append(el)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    p_pr.insert_element_before(bdr, *PPR_AFTER_BDR)
    p_pr.insert_element_before(shd, *PPR_AFTER_BDR[1:])


def add_field(paragraph, instr, cached=''):
    def fld(t):
        r = OxmlElement('w:r')
        f = OxmlElement('w:fldChar')
        f.set(qn('w:fldCharType'), t)
        r.append(f)
        return r
    paragraph._p.append(fld('begin'))
    r = OxmlElement('w:r')
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = f' {instr} '
    r.append(it)
    paragraph._p.append(r)
    paragraph._p.append(fld('separate'))
    paragraph.add_run(cached)
    paragraph._p.append(fld('end'))


def set_page_numbering(section, fmt, start=1):
    pg = OxmlElement('w:pgNumType')
    pg.set(qn('w:fmt'), fmt)
    pg.set(qn('w:start'), str(start))
    section._sectPr.insert_element_before(pg, *SECT_AFTER_PGNUM)


def set_page_border(section):
    borders = OxmlElement('w:pgBorders')
    borders.set(qn('w:offsetFrom'), 'page')
    for side in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'), 'double')
        el.set(qn('w:sz'), '12')
        el.set(qn('w:space'), '24')
        el.set(qn('w:color'), NAVY)
        borders.append(el)
    # pgBorders must come after pgMar / before cols etc. - insert after pgSz/pgMar.
    sect = section._sectPr
    anchor = sect.find(qn('w:pgMar'))
    anchor.addnext(borders)


def setup_styles(doc):
    st = doc.styles
    normal = st['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def style(name, base='Normal', size=12, bold=False, italic=False, align=None, before=0, after=6, font=None,
              color=None, spacing=None, keep=False, kind=1):
        try:
            s = st[name]
        except KeyError:
            s = st.add_style(name, kind)
            s.base_style = st[base]
        s.font.size = Pt(size)
        s.font.bold = bold
        s.font.italic = italic
        s.font.name = font or 'Times New Roman'
        s.font.color.rgb = RGBColor.from_string(color or '000000')
        rpr = s.element.get_or_add_rPr()
        rpr.get_or_add_rFonts().set(qn('w:eastAsia'), font or 'Times New Roman')
        rpr.get_or_add_rFonts().set(qn('w:ascii'), font or 'Times New Roman')
        rpr.get_or_add_rFonts().set(qn('w:hAnsi'), font or 'Times New Roman')
        f = s.paragraph_format
        if align is not None:
            f.alignment = align
        f.space_before = Pt(before)
        f.space_after = Pt(after)
        if spacing:
            f.line_spacing = spacing
        f.keep_with_next = keep
        return s

    style('Heading 1', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=18, keep=True, spacing=1.15)
    style('Heading 2', size=13.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=12, after=6, keep=True, spacing=1.15)
    style('Chapter Label', size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=4, keep=True, spacing=1.15)
    style('Front Title', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=18, keep=True, spacing=1.15)
    style('Figure Caption', size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=4, after=10, spacing=1.15)
    style('Table Caption', size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, keep=True, spacing=1.15)
    style('Figure Note', size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=12, spacing=1.3)
    style('Code', size=8, font='Courier New', align=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=0, spacing=1.0)
    style('Code Title', size=8.5, bold=True, font='Arial', color=NAVY, align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=0,
          spacing=1.0, keep=True)
    style('Table Text', size=10, align=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=0, spacing=1.1)
    for lvl in (1, 2):
        s = style(f'TOC {lvl}', size=12, bold=(lvl == 1), align=WD_ALIGN_PARAGRAPH.LEFT, before=6 if lvl == 1 else 0,
                  after=2, spacing=1.15)
        s.paragraph_format.left_indent = Mm(0 if lvl == 1 else 8)
        s.paragraph_format.tab_stops.add_tab_stop(Mm(TEXT_W_MM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    s = style('Table of Figures', size=12, align=WD_ALIGN_PARAGRAPH.LEFT, after=2, spacing=1.15)
    s.paragraph_format.tab_stops.add_tab_stop(Mm(TEXT_W_MM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    for name in ('List Bullet', 'List Number'):
        st[name].paragraph_format.space_after = Pt(3)
        st[name].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def docx_inline(p, text, size=None):
    for t, kind in inline_parts(text):
        lines = t.split('\n')
        for k, line in enumerate(lines):
            if k:
                p.add_run().add_break()
            r = p.add_run(line)
            if kind == 'b':
                r.bold = True
            elif kind == 'code':
                r.font.name = 'Courier New'
                r.font.size = Pt(10)
            if size:
                r.font.size = Pt(size)


def docx_code(doc, lang, text, opts):
    if opts.get('title'):
        t = doc.add_paragraph(opts['title'], style='Code Title')
        para_shading_border(t, fill='E8EEF8')
    start = opts.get('start')
    lines = highlight(lang, text)
    width = len(str(start + len(lines))) if start else 0
    for i, line in enumerate(lines):
        p = doc.add_paragraph(style='Code')
        para_shading_border(p)
        if start:
            indent = Pt(4.8 * (width + 2))
            p.paragraph_format.left_indent = indent
            p.paragraph_format.first_line_indent = -indent
            r = p.add_run(str(start + i).rjust(width) + '  ')
            r.font.color.rgb = RGBColor.from_string('8A94A6')
        for t, st in line:
            r = p.add_run(t)
            if st:
                color, bold, italic = st
                r.font.color.rgb = RGBColor.from_string(color)
                r.bold = bold or None
                r.italic = italic or None
        if i == len(lines) - 1:
            p.paragraph_format.space_after = Pt(10)
    return


def docx_list_field(doc, title, instr, rows, pages, kind):
    doc.add_paragraph(title, style='Front Title').paragraph_format.page_break_before = True
    style = {'toc': None, 'lof': 'Table of Figures', 'lot': 'Table of Figures'}[kind]
    paras = []
    for row in rows:
        if kind == 'toc':
            level, text, hid = row
            if text.startswith(('CHAPTER', 'APPENDIX')):
                text = text.split('  ', 1)[1]
            p = doc.add_paragraph(style=f'TOC {level}')
        else:
            label, text, hid = row
            text = f'{label}: {text}'
            p = doc.add_paragraph(style=style)
        p.add_run(f'{text}\t{pages.get(hid, "")}')
        paras.append(p)
    if not paras:
        return
    # Wrap the cached entries in a real Word field so "Update field" rebuilds them.
    first, last = paras[0]._p, paras[-1]._p

    def fld(t):
        r = OxmlElement('w:r')
        f = OxmlElement('w:fldChar')
        f.set(qn('w:fldCharType'), t)
        r.append(f)
        return r
    ppr = first.find(qn('w:pPr'))
    begin = fld('begin')
    instr_r = OxmlElement('w:r')
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = f' {instr} '
    instr_r.append(it)
    sep = fld('separate')
    anchor = ppr if ppr is not None else None
    for el in (sep, instr_r, begin):
        if anchor is not None:
            anchor.addnext(el)
        else:
            first.insert(0, el)
    last.append(fld('end'))


def build_docx(items, pages, out_docx):
    doc = Document()
    setup_styles(doc)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin, sec.right_margin = Mm(32), Mm(25)
    sec.top_margin, sec.bottom_margin = Mm(25), Mm(22)
    sec.header_distance, sec.footer_distance = Mm(12), Mm(11)

    # ---------------- title page
    set_page_border(sec)

    def tp(text, size, bold=False, italic=False, color=None, before=0, after=6, spacing=1.2):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = spacing
        r = p.add_run(text)
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        return p
    tp('A MINI PROJECT REPORT', 15, bold=True, after=4)
    tp('on', 13, italic=True, after=4)
    tp(C.TITLE.upper(), 21, bold=True, color=NAVY, after=20, spacing=1.25)
    tp('Submitted in partial fulfilment of the requirements of the Mini Project for the degree of', 12.5, after=2)
    tp('BACHELOR OF COMPUTER APPLICATIONS', 14, bold=True, after=26)
    tp('Submitted by', 13, italic=True, after=8)
    t = doc.add_table(rows=3, cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row, (k, v) in zip(t.rows, (('Class', C.CLASS), ('Name', C.STUDENT), ('Register Number', C.REGNO))):
        for cell, text, w, bold in zip(row.cells, (k, ':', v), (Mm(48), Mm(6), Mm(50)), (True, False, False)):
            cell.width = w
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(4)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(text)
            r.font.size = Pt(14)
            r.bold = bold
    tp('Guided by', 13, italic=True, before=26, after=8)
    tp(C.GUIDE, 16, bold=True, after=0)
    tp(C.MONTH.upper(), 13, bold=True, before=90, after=0)

    # ---------------- front matter section (roman numbers)
    front = doc.add_section(WD_SECTION.NEW_PAGE)
    set_page_numbering(front, 'lowerRoman', 1)
    front.footer.is_linked_to_previous = False
    front.header.is_linked_to_previous = False
    fp = front.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(fp, 'PAGE', '1')
    # Section 0 (title) gets no number: its footer stays empty.

    toc, lof, lot = toc_entries(items)
    first_front = True
    body_started = False
    for b, meta in items:
        kind = b[0]
        if kind == 'chapter' and not body_started:
            body_started = True
            body = doc.add_section(WD_SECTION.NEW_PAGE)
            set_page_numbering(body, 'decimal', 1)
            for hf in (body.footer, body.header):
                hf.is_linked_to_previous = False
            p = body.footer.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_field(p, 'PAGE', '1')
            hp = body.header.paragraphs[0]
            hp.text = ''
            hp.paragraph_format.tab_stops.add_tab_stop(Mm(TEXT_W_MM), WD_TAB_ALIGNMENT.RIGHT)
            r = hp.add_run(f'{C.TITLE}\t{C.SHORT}')
            r.italic = True
            r.font.size = Pt(9.5)
            ppr = hp._p.get_or_add_pPr()
            bdr = OxmlElement('w:pBdr')
            bt = OxmlElement('w:bottom')
            for k, v in (('val', 'single'), ('sz', '4'), ('space', '1'), ('color', NAVY)):
                bt.set(qn(f'w:{k}'), v)
            bdr.append(bt)
            ppr.insert_element_before(bdr, *PPR_AFTER_BDR)
            first_chapter = True
        if kind == 'front':
            p = doc.add_paragraph(b[1], style='Heading 1')
            p.paragraph_format.page_break_before = not first_front
            first_front = False
        elif kind == 'toc':
            docx_list_field(doc, 'TABLE OF CONTENTS', 'TOC \\o "1-2" \\h \\z \\u', toc, pages, 'toc')
        elif kind == 'lof':
            docx_list_field(doc, 'LIST OF FIGURES', 'TOC \\h \\z \\t "Figure Caption,1"', lof, pages, 'lof')
        elif kind == 'lot':
            docx_list_field(doc, 'LIST OF TABLES', 'TOC \\h \\z \\t "Table Caption,1"', lot, pages, 'lot')
        elif kind == 'chapter':
            label = (f'{b[3]} {b[1]}' if len(b) > 3 else f'CHAPTER {b[1]}') if b[1] else ''
            if label:
                lp = doc.add_paragraph(label, style='Chapter Label')
                lp.paragraph_format.page_break_before = not first_chapter
                doc.add_paragraph(b[2], style='Heading 1')
            else:
                doc.add_paragraph(b[2], style='Heading 1').paragraph_format.page_break_before = not first_chapter
            first_chapter = False
        elif kind == 'h2':
            doc.add_paragraph(b[1], style='Heading 2')
        elif kind == 'p':
            docx_inline(doc.add_paragraph(), b[1])
        elif kind == 'right':
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(30)
            docx_inline(p, b[1])
        elif kind in ('ul', 'ol'):
            for i, x in enumerate(b[1], 1):
                if kind == 'ul':
                    docx_inline(doc.add_paragraph(style='List Bullet'), x)
                else:
                    p = doc.add_paragraph()
                    p.paragraph_format.left_indent = Mm(8)
                    p.paragraph_format.first_line_indent = Mm(-6)
                    p.paragraph_format.space_after = Pt(3)
                    p.add_run(f'{i}.\t')
                    p.paragraph_format.tab_stops.add_tab_stop(Mm(8))
                    docx_inline(p, x)
        elif kind == 'table':
            _, caption, headers, rows, widths = b
            doc.add_paragraph(f'{meta["label"]}: {caption}', style='Table Caption')
            t = doc.add_table(rows=1 + len(rows), cols=len(headers))
            t.style = 'Table Grid'
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            tot = sum(widths)
            for ri, row in enumerate([headers] + rows):
                tr = t.rows[ri]
                if ri == 0:
                    trpr = tr._tr.get_or_add_trPr()
                    h = OxmlElement('w:tblHeader')
                    h.set(qn('w:val'), 'true')
                    trpr.append(h)
                cant = OxmlElement('w:cantSplit')
                tr._tr.get_or_add_trPr().append(cant)
                for ci, text in enumerate(row):
                    cell = tr.cells[ci]
                    cell.width = Mm(TEXT_W_MM * widths[ci] / tot)
                    p = cell.paragraphs[0]
                    p.style = doc.styles['Table Text']
                    if ri == 0:
                        p.add_run(text).bold = True
                        set_cell_shading(cell, 'DBE5F4')
                    else:
                        docx_inline(p, text)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif kind == 'fig':
            path, caption, max_h = b[1], b[2], b[3]
            note = b[4] if len(b) > 4 else ''
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.line_spacing = 1.0
            p.add_run().add_picture(path, width=Mm(image_size_mm(path, max_h)))
            doc.add_paragraph(f'{meta["label"]}: {caption}', style='Figure Caption')
            if note:
                docx_inline(doc.add_paragraph(style='Figure Note'), note)
        elif kind == 'code':
            docx_code(doc, b[1], b[2], b[3])
        elif kind == 'sig':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(48)
            p.paragraph_format.tab_stops.add_tab_stop(Mm(TEXT_W_MM), WD_TAB_ALIGNMENT.RIGHT)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            left = [f'{k}: ____________________' for k, _ in b[1]]
            right = ['____________________', 'Signature of the Student'] + b[2]
            for i in range(max(len(left), len(right))):
                if i:
                    p.add_run().add_break()
                p.add_run(left[i] if i < len(left) else '')
                p.add_run('\t')
                r = p.add_run(right[i] if i < len(right) else '')
                r.bold = (i == 2)

    # Ask Word to refresh the TOC / lists (page numbers) when the file is opened.
    upd = OxmlElement('w:updateFields')
    upd.set(qn('w:val'), 'true')
    settings = doc.settings.element
    after = [qn(f'w:{t}') for t in ('hdrShapeDefaults', 'footnotePr', 'endnotePr', 'compat', 'docVars', 'rsids',
                                     'mathPr', 'attachedSchema', 'themeFontLang', 'clrSchemeMapping',
                                     'doNotIncludeSubdocsInStats', 'doNotAutoCompressPictures', 'forceUpgrade',
                                     'captions', 'readModeInkLockDown', 'smartTagType', 'schemaLibrary',
                                     'shapeDefaults', 'doNotEmbedSmartTags', 'decimalSymbol', 'listSeparator')]
    nxt = next((c for c in settings if c.tag in after), None)
    if nxt is not None:
        nxt.addprevious(upd)
    else:
        settings.append(upd)
    core = doc.core_properties
    core.title = f'{C.TITLE} - Mini Project Report'
    core.author = f'{C.STUDENT} ({C.REGNO})'
    core.subject = f'BCA Mini Project - {C.CLASS} - Guided by {C.GUIDE}'
    doc.save(out_docx)


def main():
    items = numbered(C.build_content())
    out_pdf = os.path.join(C.REPORT, OUT_NAME + '.pdf')
    out_docx = os.path.join(C.REPORT, OUT_NAME + '.docx')
    pages, n = build_pdf(items, out_pdf)
    print(f'PDF  : {out_pdf} ({n} pages)')
    build_docx(items, pages, out_docx)
    print(f'DOCX : {out_docx}')


if __name__ == '__main__':
    main()
