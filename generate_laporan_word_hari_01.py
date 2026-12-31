"""Generate the upgraded YEKVO-standard Word report (.docx) for Hari 01 (CH00-CH06).

Includes:
- Cover page + Deliverable Directory Table (with PASS/OPEN status badges)
- 4 embedded high-DPI PNG diagrams (Hierarchy, FSM, Word-to-ALU, Digital Timing Trace)
- Step-by-step Expected vs Observed vs Status tables from CSV/JSON evidence
- Real isolated unified .diff defect patches, actual failure logs, and REPAIR_DIFF_BYTES=0 proofs
- 7 formal 2-column Engineering Evidence Records (EV-D1-00 .. EV-D1-06) with Proven / NOT Proven
- Formal Gate Hari 1 Sign-Off sheet + Confidence Checks + Source RTL + SHA-256 Manifest

Output: e:/MAGANGHUB/PR-01/LAPORAN_HARI_01_PR-01_MUHAMMAD_FAHMI.docx
"""
from __future__ import annotations

import csv
import html
import json
import re
import struct
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DOCX = ROOT / "LAPORAN_HARI_01_PR-01_MUHAMMAD_FAHMI_v2_clean.docx"

# Clean, restrained academic/engineering palette (no bright/rainbow fills)
NAVY = "2C3E50"
BLUE = "34495E"
TEAL = "4A5568"
LIGHT_BG = "F4F6F8"
ALT_ROW = "FAFAFB"
CODE_BG = "F7F7F7"
WARN_BG = "F8F9FA"
WARN_BORDER = "64748B"
PASS_BG = "FFFFFF"
PASS_TEXT = "1F2933"
OPEN_BG = "FFFFFF"
OPEN_TEXT = "475569"
BORDER = "D1D5DB"
MUTED = "52606D"
TEXT = "1F2933"

FIGURES = [
    ("rIdImg1", "image1.png", ROOT / "evidence" / "figures" / "fig1_edurv32_hierarchy.png"),
    ("rIdImg2", "image2.png", ROOT / "evidence" / "figures" / "fig2_ch03_fsm_sequencer.png"),
    ("rIdImg3", "image3.png", ROOT / "evidence" / "figures" / "fig3_ch06_word_to_alu.png"),
    ("rIdImg4", "image4.png", ROOT / "evidence" / "figures" / "fig4_digital_timing_traces.png"),
]


def x(s: str) -> str:
    return html.escape(s, quote=False)


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG file: {path}")
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def clean_latex_inline(s: str) -> str:
    repl = [
        (r"\\text\{([^}]*)\}", r"\1"),
        (r"\\mathbf\{([^}]*)\}", r"\1"),
        (r"\\mathrm\{([^}]*)\}", r"\1"),
        (r"\\max", "max"),
        (r"\\min", "min"),
        (r"\\sum_\{([^}]*)\}\^\{([^}]*)\}", r"Σ(\1..\2)"),
        (r"\\le", "≤"),
        (r"\\ge", "≥"),
        (r"\\neg", "¬"),
        (r"\\wedge", "∧"),
        (r"\\vee", "∨"),
        (r"\\oplus", "⊕"),
        (r"\\approx", "≈"),
        (r"\\propto", "∝"),
        (r"\\exp", "exp"),
        (r"\\Rightarrow", "⇒"),
        (r"\\rightarrow", "→"),
        (r"\\to", "→"),
        (r"\\times", "×"),
        (r"\\tau", "τ"),
        (r"\\{", "{"),
        (r"\\}", "}"),
    ]

    def _strip(m: re.Match) -> str:
        inner = m.group(1)
        for pat, rep in repl:
            inner = re.sub(pat, rep, inner)
        return inner.replace("_", "").replace("{", "").replace("}", "")

    return re.sub(r"\$([^$\n]+)\$", _strip, s)


def inline_runs(text: str, base_size: int = 19, base_color: str = TEXT, base_bold: bool = False, base_italic: bool = False) -> str:
    text = clean_latex_inline(text).replace("&nbsp;", " ")
    pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|\*[^*\s][^*]*\*)")
    parts = pattern.split(text)
    out = []
    for part in parts:
        if not part:
            continue
        bold, italic, color, font, size, shd, txt = base_bold, base_italic, base_color, "Calibri", base_size, "", part
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            bold = True
            txt = part[2:-2]
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            font = "Consolas"
            size = max(14, base_size - 2)
            color = "0B3D6E"
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{CODE_BG}"/>'
            txt = part[1:-1]
        elif part.startswith("[") and "](" in part and part.endswith(")"):
            m = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part)
            if m:
                txt = m.group(1)
                color = BLUE
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            italic = True
            txt = part[1:-1]

        rpr = [
            f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>',
            f'<w:color w:val="{color}"/>',
            f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>',
        ]
        if bold:
            rpr.append("<w:b/>")
        if italic:
            rpr.append("<w:i/>")
        if shd:
            rpr.append(shd)
        txt = txt.replace("**", "").replace("`", "")
        out.append(f'<w:r><w:rPr>{"".join(rpr)}</w:rPr><w:t xml:space="preserve">{x(txt)}</w:t></w:r>')
    return "".join(out)


def p_xml(runs: str, style: str = "", before: int = 0, after: int = 75, line: int = 245,
          align: str = "", shd_fill: str = "", bottom_border: str = "",
          indent_left: int = 0, hanging: int = 0, keep_next: bool = False) -> str:
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr.append(f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>')
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    if indent_left or hanging:
        h_attr = f' w:hanging="{hanging}"' if hanging else ""
        ppr.append(f'<w:ind w:left="{indent_left}"{h_attr}/>')
    if shd_fill:
        ppr.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{shd_fill}"/>')
    if bottom_border:
        ppr.append(f'<w:pBdr>{bottom_border}</w:pBdr>')
    return f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{runs}</w:p>'


def page_break() -> str:
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def heading(text: str, level: int = 1) -> str:
    if level == 1:
        return p_xml(
            inline_runs(text, base_size=28, base_color=NAVY, base_bold=True),
            style="Heading1",
            before=200, after=95, line=270,
            bottom_border=f'<w:bottom w:val="single" w:sz="12" w:space="4" w:color="{NAVY}"/>',
            keep_next=True,
        )
    if level == 2:
        return p_xml(
            inline_runs(text, base_size=22, base_color=BLUE, base_bold=True),
            style="Heading2",
            before=150, after=60, line=250,
            keep_next=True,
        )
    return p_xml(
        inline_runs(text, base_size=19, base_color=TEAL, base_bold=True),
        style="Heading3",
        before=110, after=45, line=235,
        keep_next=True,
    )


def body_p(text: str, after: int = 70) -> str:
    return p_xml(inline_runs(text, base_size=18), before=0, after=after, line=245)


def bullet_p(text: str, marker: str = "•", color: str = BLUE, indent: int = 320) -> str:
    mrun = f'<w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:color w:val="{color}"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr><w:t xml:space="preserve">{x(marker)}  </w:t></w:r>'
    return p_xml(mrun + inline_runs(text, base_size=18), before=0, after=38, line=235, indent_left=indent, hanging=180)


def figure_block(rid: str, path: Path, caption: str, doc_pr_id: int, max_width_emu: int = 6100000) -> str:
    pw, ph = png_size(path)
    cx = max_width_emu
    cy = int(cx * ph / pw)
    drawing = (
        f'<w:drawing>'
        f'<wp:inline distT="40000" distB="40000" distL="0" distR="0" '
        f'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:docPr id="{doc_pr_id}" name="Figure{doc_pr_id}"/>'
        f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{doc_pr_id}" name="{x(path.name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>'
        f'<a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        f'</pic:pic></a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing>'
    )
    img_p = f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="80" w:after="40"/><w:keepNext/></w:pPr><w:r>{drawing}</w:r></w:p>'
    cap_p = p_xml(
        inline_runs(caption, base_size=15, base_color=MUTED, base_italic=True),
        before=0, after=100, line=200, align="center",
    )
    return img_p + cap_p


def callout_box(title: str, lines: list[str], fill: str = LIGHT_BG, border_color: str = BLUE) -> str:
    total_w = 9638
    inner = [p_xml(inline_runs(title, base_size=18, base_color=NAVY, base_bold=True), before=30, after=30, line=225)]
    for ln in lines:
        inner.append(p_xml(inline_runs(ln, base_size=16, base_color=TEXT), before=0, after=28, line=220))
    return (
        '<w:tbl><w:tblPr>'
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="75" w:type="dxa"/><w:left w:w="140" w:type="dxa"/>'
        '<w:bottom w:w="75" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr>'
        f'<w:tblGrid><w:gridCol w:w="{total_w}"/></w:tblGrid>'
        '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc>'
        f'<w:tcPr><w:tcW w:w="{total_w}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{fill}"/></w:tcPr>'
        + "".join(inner)
        + '</w:tc></w:tr></w:tbl>'
        + p_xml("", before=0, after=50, line=100)
    )


def code_block(code: str, title: str = "", font_size: int = 14) -> str:
    total_w = 9638
    paras = []
    if title:
        paras.append(p_xml(inline_runs(title, base_size=15, base_color=NAVY, base_bold=True), before=10, after=25, line=190))
    for ln in code.rstrip("\n").splitlines():
        col = "1F2933"
        run = (
            f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
            f'<w:color w:val="{col}"/><w:sz w:val="{font_size}"/><w:szCs w:val="{font_size}"/></w:rPr>'
            f'<w:t xml:space="preserve">{x(ln if ln else " ")}</w:t></w:r>'
        )
        paras.append(p_xml(run, before=0, after=0, line=185))
    return (
        '<w:tbl><w:tblPr>'
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:left w:val="single" w:sz="16" w:space="0" w:color="{BLUE}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="120" w:type="dxa"/>'
        '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr>'
        f'<w:tblGrid><w:gridCol w:w="{total_w}"/></w:tblGrid>'
        '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc>'
        f'<w:tcPr><w:tcW w:w="{total_w}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{CODE_BG}"/></w:tcPr>'
        + "".join(paras)
        + '</w:tc></w:tr></w:tbl>'
        + p_xml("", before=0, after=45, line=90)
    )


def make_table(headers: list[str], rows: list[list[str]], col_weights: list[float] | None = None, font_size: int = 15) -> str:
    total_w = 9638
    ncols = max(len(headers), max((len(r) for r in rows), default=1))
    if not col_weights or len(col_weights) != ncols:
        lens = []
        for i in range(ncols):
            mx = len(headers[i]) if i < len(headers) else 6
            for r in rows[:20]:
                if i < len(r):
                    mx = max(mx, min(55, len(r[i])))
            lens.append(max(8, mx))
        col_weights = lens
    s = sum(col_weights)
    widths = [max(460, int(total_w * w / s)) for w in col_weights]
    widths[-1] += total_w - sum(widths)

    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = []

    h_cells = []
    for i in range(ncols):
        htxt = headers[i] if i < len(headers) else ""
        h_cells.append(
            f'<w:tc><w:tcPr><w:tcW w:w="{widths[i]}" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="{NAVY}"/>'
            '<w:vAlign w:val="center"/></w:tcPr>'
            + p_xml(inline_runs(htxt, base_size=font_size, base_color="FFFFFF", base_bold=True), before=18, after=18, line=200)
            + '</w:tc>'
        )
    trs.append('<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' + "".join(h_cells) + '</w:tr>')

    for ridx, r in enumerate(rows):
        row_bg = ALT_ROW if ridx % 2 == 1 else "FFFFFF"
        cells = []
        for i in range(ncols):
            val = r[i] if i < len(r) else ""
            c_bg, c_color, c_bold = row_bg, TEXT, False
            up = val.upper().strip(" *`")
            if up in ("PASS", "CLEAN", "TERDETEKSI", "TRUE", "YES", "OK", "FROZEN"):
                c_bold = True
            elif up in ("OPEN/NOT RUN", "OPEN", "FAIL", "NOT INSTALLED"):
                c_color, c_bold = OPEN_TEXT, True
            cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{widths[i]}" w:type="dxa"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{c_bg}"/>'
                '<w:vAlign w:val="top"/></w:tcPr>'
                + p_xml(inline_runs(val, base_size=font_size, base_color=c_color, base_bold=c_bold), before=16, after=16, line=195)
                + '</w:tc>'
            )
        trs.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(cells) + '</w:tr>')

    return (
        '<w:tbl><w:tblPr>'
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="45" w:type="dxa"/><w:left w:w="75" w:type="dxa"/>'
        '<w:bottom w:w="45" w:type="dxa"/><w:right w:w="75" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr>'
        f'<w:tblGrid>{grid}</w:tblGrid>'
        + "".join(trs)
        + '</w:tbl>'
        + p_xml("", before=0, after=50, line=95)
    )


def evidence_card(title: str, pairs_4: list[tuple[str, str, str, str]], wide_rows: list[tuple[str, str]]) -> str:
    """YEKVO-style 2-column / 4-cell Engineering Evidence Record card."""
    total_w = 9638
    widths = [1850, 2969, 1850, 2969]
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = []
    # Title bar
    trs.append(
        '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
        f'<w:tc><w:tcPr><w:tcW w:w="{total_w}" w:type="dxa"/><w:gridSpan w:val="4"/>'
        f'<w:shd w:val="clear" w:color="auto" w:fill="{NAVY}"/></w:tcPr>'
        + p_xml(inline_runs(title, base_size=16, base_color="FFFFFF", base_bold=True), before=22, after=22, line=205)
        + '</w:tc></w:tr>'
    )
    for k1, v1, k2, v2 in pairs_4:
        trs.append(
            '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
            f'<w:tc><w:tcPr><w:tcW w:w="{widths[0]}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{LIGHT_BG}"/></w:tcPr>'
            + p_xml(inline_runs(k1, base_size=14, base_color=NAVY, base_bold=True), before=14, after=14, line=185) + '</w:tc>'
            f'<w:tc><w:tcPr><w:tcW w:w="{widths[1]}" w:type="dxa"/></w:tcPr>'
            + p_xml(inline_runs(v1, base_size=14, base_color=TEXT), before=14, after=14, line=185) + '</w:tc>'
            f'<w:tc><w:tcPr><w:tcW w:w="{widths[2]}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{LIGHT_BG}"/></w:tcPr>'
            + p_xml(inline_runs(k2, base_size=14, base_color=NAVY, base_bold=True), before=14, after=14, line=185) + '</w:tc>'
            f'<w:tc><w:tcPr><w:tcW w:w="{widths[3]}" w:type="dxa"/></w:tcPr>'
            + p_xml(inline_runs(v2, base_size=14, base_color=TEXT, base_bold=("PASS" in v2.upper() or "OPEN" in v2.upper())), before=14, after=14, line=185) + '</w:tc>'
            '</w:tr>'
        )
    for k, v in wide_rows:
        trs.append(
            '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
            f'<w:tc><w:tcPr><w:tcW w:w="{widths[0]}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{LIGHT_BG}"/></w:tcPr>'
            + p_xml(inline_runs(k, base_size=14, base_color=NAVY, base_bold=True), before=14, after=14, line=185) + '</w:tc>'
            f'<w:tc><w:tcPr><w:tcW w:w="{widths[1]+widths[2]+widths[3]}" w:type="dxa"/><w:gridSpan w:val="3"/></w:tcPr>'
            + p_xml(inline_runs(v, base_size=14, base_color=TEXT), before=14, after=14, line=185) + '</w:tc>'
            '</w:tr>'
        )
    return (
        '<w:tbl><w:tblPr>'
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="70" w:type="dxa"/>'
        '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr>'
        f'<w:tblGrid>{grid}</w:tblGrid>'
        + "".join(trs)
        + '</w:tbl>'
        + p_xml("", before=0, after=70, line=100)
    )


def md_to_ooxml(md_text: str, heading_offset: int = 1, skip_first_h1: bool = False) -> str:
    lines = md_text.splitlines()
    blocks: list[str] = []
    i = 0
    skipped_h1 = False
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not stripped or stripped == "---":
            i += 1
            continue
        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            blocks.append(code_block("\n".join(code_lines)))
            continue
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            htxt = hm.group(2).strip()
            if skip_first_h1 and lvl == 1 and not skipped_h1:
                skipped_h1 = True
                i += 1
                continue
            blocks.append(heading(htxt, min(3, lvl + heading_offset)))
            i += 1
            continue
        if stripped.startswith(">"):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            blocks.append(callout_box("Catatan Penting", q_lines, fill=WARN_BG, border_color=WARN_BORDER))
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|") and "---" in lines[i + 1]:
            def split_row(r: str) -> list[str]:
                return [c.strip() for c in r.strip().strip("|").split("|")]
            headers = split_row(lines[i])
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            blocks.append(make_table(headers, rows, font_size=14))
            continue
        cm = re.match(r"^-\s+\[([ x~])\]\s+(.*)$", stripped)
        if cm:
            flag, txt = cm.group(1), cm.group(2)
            sym = "☑" if flag == "x" else ("◐" if flag == "~" else "☐")
            col = TEXT if flag == "x" else MUTED
            blocks.append(bullet_p(txt, marker=sym, color=col, indent=320))
            i += 1
            continue
        bm = re.match(r"^[-*]\s+(.*)$", stripped)
        if bm:
            blocks.append(bullet_p(bm.group(1), marker="•", color=BLUE, indent=480 if raw.startswith("  ") else 300))
            i += 1
            continue
        nm = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if nm:
            blocks.append(bullet_p(nm.group(2), marker=f"{nm.group(1)}.", color=NAVY, indent=480 if raw.startswith("  ") else 320))
            i += 1
            continue
        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt == "---" or nxt.startswith("#") or nxt.startswith("```")
                    or nxt.startswith(">") or nxt.startswith("|")
                    or re.match(r"^[-*]\s+", nxt) or re.match(r"^\d+\.\s+", nxt)):
                break
            para.append(nxt)
            i += 1
        blocks.append(body_p(" ".join(para)))
    return "".join(blocks)


def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def read_csv_table(rel: str, max_rows: int = 25) -> tuple[list[str], list[list[str]], int]:
    with (ROOT / rel).open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return (rows[0], rows[1:1 + max_rows], len(rows) - 1) if rows else ([], [], 0)


def build_body() -> str:
    manifest = json.loads(read_text("evidence/MANIFEST_HARI_01.json"))
    tool_txt = read_text("evidence/tool_versions.txt")
    parts: list[str] = []

    # ==================== PAGE 1: YEKVO-STYLE COVER ====================
    parts.append(p_xml(
        inline_runs("LAPORAN EVIDENCE & DELIVERABLE WBS HARI 1", base_size=34, base_color=NAVY, base_bold=True),
        before=220, after=40, line=280, align="center",
    ))
    parts.append(p_xml(
        inline_runs("LOGIC TO INSTRUCTION DECODE (EDURV-32, BAB 0–6)", base_size=26, base_color=BLUE, base_bold=True),
        before=0, after=180, line=260, align="center",
    ))
    parts.append(make_table(
        ["Parameter Proyek", "Keterangan"],
        [
            ["Peserta / Pemilik Proyek", "**PR-01 — Muhammad Fahmi**"],
            ["Dokumen Pengendali", "`YEKVO_WBS_Processor_Design_CH00_CH18_4_Hari.pdf` (R1) — Hari 01 (`PR-D1.00` s.d. `PR-D1.06`)"],
            ["Buku Acuan Utama", "Kuntjoro Pinardi, Ferdi Surya Prayoga, Azita Nadiya Noorazlina — *AI-Assisted RISC-V Processor Engineering, Part I* (2026), Bab 0–6 (hal. 1–222)"],
            ["Baseline Arsitektur", "EduRV-32 (target 37 instruksi RV32I executable pada Bab 0–18; `FENCE/ECALL/EBREAK` deferred)"],
            ["Toolchain Terverifikasi", "`Python 3.13.0` + `Git 2.56.1.windows.2` (lokal Windows 11)"],
            ["Toolchain EDA / SV", "`iverilog`, `vvp`, `verilator`, `yosys`, `gtkwave`, `riscv64-unknown-elf-gcc`: **`OPEN/NOT RUN`** (belum terpasang lokal)"],
            ["Lokasi Workspace Aktif", "`e:\\MAGANGHUB\\PR-01\\`"],
            ["Keputusan Gate H1", "**PASS (Python Oracle & Mutasi 7/7 Bab)** | Simulasi SV & Waveform VCD: **`OPEN/NOT RUN`**"],
        ],
        col_weights=[32, 68],
        font_size=16,
    ))
    parts.append(make_table(
        ["Direktori PR-01/", "Isi & Fungsi Deliverable", "Status"],
        [
            ["`CH00/`", "Baseline metodologi BIBC, `and_gate.sv/.py`, notebook, AI review, Confidence Check (16 item)", "PASS"],
            ["`CH01/`", "Noise margin, NB01-001..002, RTL01-001..003, ISA01-001..003, Bitfield Inspector (120 vec)", "PASS"],
            ["`CH02/`", "MUX/Dec/Prio8/Cmp32, NB02-001..003, RTL02-001..004, ISA02-001..003, Field Router (128 vec)", "PASS"],
            ["`CH03/`", "DFF/Reg/Cnt/UpDown/FSM3/Sync2, NB3-001..006, Control Sequencer (9 skenario + 3 mutan)", "PASS"],
            ["`CH04/`", "ALU Frozen (`edurv32_alu.sv`), 1.316 vektor, NB4/RTL4/ISA4, **8/8 mutan wajib**", "PASS"],
            ["`CH05/`", "RegFile Frozen (`edurv32_regfile.sv`), scoreboard 1.000 siklus, RF–ALU slice, **6/6 mutan**", "PASS"],
            ["`CH06/`", "Field/ImmGen/ALU-Decode Frozen, 200 round-trip, `0x00C283B3 -> 18`, **9/9 mutan**", "PASS"],
            ["`requirements/`", "Interface Contracts, HDS-RF/DEC, 7 ADR, Change Control, RTM, Progress Baseline", "PASS"],
            ["`evidence/mutations/`", "Patch `.diff` nyata (`MUT-00/04/05/06`), log kegagalan aktual, bukti `REPAIR_DIFF_BYTES=0`", "PASS"],
            ["`evidence/figures/`", "4 diagram PNG resolusi tinggi (Hierarki, FSM, Word-to-ALU, Timing Trace Model Python)", "PASS"],
            ["`evidence/sv_logs/`", "Output `iverilog`/`vvp`/`verilator`/`yosys`/`gtkwave` (skrip siap pakai tersedia)", "OPEN/NOT RUN"],
        ],
        col_weights=[24, 62, 14],
        font_size=14,
    ))
    parts.append(callout_box(
        "Pernyataan Kejujuran Rekayasa (No False Readiness — Bab 0.3.2)",
        [
            "Laporan ini disusun mengikuti standar **Evidence-Driven Engineering** YEKVO. Seluruh status **PASS** didukung eksekusi nyata pada `Python 3.13.0`, patch `.diff` terisolasi, log kegagalan aktual, dan hash SHA-256. Simulasi SystemVerilog dan tangkapan GTKWave VCD **belum dijalankan** karena toolchain EDA belum terpasang di mesin lokal, sehingga dicatat jujur sebagai **`OPEN/NOT RUN`** (Gambar 4 adalah render trace model Python, bukan GTKWave).",
        ],
        fill=WARN_BG, border_color=WARN_BORDER,
    ))
    parts.append(page_break())

    # ==================== PAGE 2-3: ARSITEKTUR & DIAGRAM BLOK ====================
    parts.append(heading("1. Arsitektur Hierarki EduRV-32 & Kontrak Antarmuka Frozen", 1))
    parts.append(body_p(
        "Bab 0–6 membangun rantai fondasi lengkap **EduRV-32** dari gerbang logika primitif hingga jalur eksekusi "
        "`machine word -> decode -> register file read -> 32-bit ALU`. Antarmuka `edurv32_alu` (Bab 4), "
        "`edurv32_regfile` (Bab 5), dan ketiga modul decode (Bab 6) berstatus **FROZEN** tanpa perubahan pasca-pembekuan."
    ))
    parts.append(figure_block(
        "rIdImg1", FIGURES[0][2],
        "Gambar 1 — Diagram blok hierarki EduRV-32 Hari 01 (Bab 0–6), memperlihatkan modul frozen dan batas cakupan yang masih deferred ke Hari 02–04.",
        1,
    ))
    parts.append(heading("1.1 Ringkasan Kontrak Port Modul Utama (Frozen)", 2))
    parts.append(make_table(
        ["Modul RTL", "Bab", "Port Input Utama", "Port Output Utama", "Status"],
        [
            ["`edurv32_alu.sv`", "Ch04", "`a_i[31:0]`, `b_i[31:0]`, `operation_i[3:0]` (`0..9`, `A..F` illegal)", "`result_o[31:0]`, `zero_o`, `negative_o`, `carry_o`, `overflow_o`, `illegal_o`", "FROZEN"],
            ["`edurv32_regfile.sv`", "Ch05", "`clk_i`, `raddr1_i[4:0]`, `raddr2_i[4:0]`, `we_i`, `waddr_i[4:0]`, `wdata_i[31:0]` (no reset)", "`rdata1_o[31:0]`, `rdata2_o[31:0]` (`x0` hardwired 0)", "FROZEN"],
            ["`edurv32_instruction_fields.sv`", "Ch06", "`instruction_i[31:0]`", "`opcode_o[6:0]`, `rd_o[4:0]`, `funct3_o[2:0]`, `rs1_o[4:0]`, `rs2_o[4:0]`, `funct7_o[6:0]`", "FROZEN"],
            ["`edurv32_imm_gen.sv`", "Ch06", "`instruction_i[31:0]`, `imm_kind_i[2:0]` (`0=I,1=S,2=B,3=U,4=J`)", "`imm_o[31:0]`, `illegal_kind_o`", "FROZEN"],
            ["`edurv32_alu_decode.sv`", "Ch06", "`opcode_i[6:0]`, `funct3_i[2:0]`, `funct7_i[6:0]`", "`alu_operation_o[3:0]`, `operand_b_is_imm_o`, `valid_o`, `illegal_o`", "FROZEN"],
            ["`edurv32_decode_rf_alu_slice.sv`", "Ch06", "`clk_i`, `instruction_i[31:0]`, `rf_we_i`, `rf_waddr_i[4:0]`, `rf_wdata_i[31:0]`", "`rd_meta_o[4:0]`, `rs1/2_data_o`, `result_o`, status ALU & decode", "PASS"],
        ],
        col_weights=[25, 7, 30, 29, 9],
        font_size=13,
    ))
    parts.append(heading("1.2 Diagram FSM Control Sequencer (CH03) & Machine-Word-to-ALU (CH06)", 2))
    parts.append(figure_block(
        "rIdImg2", FIGURES[1][2],
        "Gambar 2 — Diagram FSM 2-bit Moore `edurv32_control_sequencer` (`IDLE -> LOAD -> EXECUTE -> DONE`) dengan reset sinkron dan illegal-state recovery.",
        2,
    ))
    parts.append(figure_block(
        "rIdImg3", FIGURES[2][2],
        "Gambar 3 — Alur eksekusi anchor instruction `0x00C283B3` (`add x7, x5, x12`) dan `0x40C283B3` (`sub x7, x5, x12`) melintasi Bab 6 -> Bab 5 -> Bab 4.",
        3,
    ))
    parts.append(page_break())

    # ==================== DIGITAL TIMING TRACE ====================
    parts.append(heading("2. Digital Timing Trace (Model Python) & Tabel Verifikasi Step-by-Step", 1))
    parts.append(figure_block(
        "rIdImg4", FIGURES[3][2],
        "Gambar 4 — Visualisasi digital timing trace dari model siklus Python (CH03 Control Sequencer & CH05 Register File Collision `ADR-RF-002`). Catatan: BUKAN tangkapan GTKWave VCD.",
        4,
    ))

    parts.append(heading("2.1 Trace CH03 — Verified Control Sequencer (9/9 Skenario PASS)", 2))
    h, r, _ = read_csv_table("evidence/ch03/ch03_control_sequencer_trace.csv", max_rows=15)
    parts.append(make_table(h, [[*row] for row in r], font_size=13))

    parts.append(heading("2.2 Trace CH05 — Verified Register–ALU Slice (13/13 Kasus PASS)", 2))
    h, r, _ = read_csv_table("evidence/ch05/ch05_rf_alu_slice_trace.csv", max_rows=20)
    parts.append(make_table(h, r, font_size=13))

    parts.append(heading("2.3 Trace CH06 — Fields & Immediates (10 Word R/I/S/B/U/J)", 2))
    h, r, _ = read_csv_table("evidence/ch06/ch06_fields_and_immediates.csv", max_rows=15)
    parts.append(make_table(h, r, font_size=13))

    parts.append(heading("2.4 Trace CH06 — End-to-End Machine Word to ALU (7/7 Instruksi R-Type PASS)", 2))
    h, r, _ = read_csv_table("evidence/ch06/ch06_word_to_alu_trace.csv", max_rows=15)
    parts.append(make_table(h, r, font_size=13))
    parts.append(page_break())

    # ==================== DEFECT PATCHES & FAILURE LOGS ====================
    parts.append(heading("3. Bukti Defect Injection: Patch Diff Eksak, Log Gagal & Pemulihan 0-Byte", 1))
    parts.append(body_p(
        "Untuk membuktikan bahwa setiap oracle dan tes benar-benar sensitif terhadap bug fungsional nyata, dilakukan "
        "injeksi cacat terisolasi (**PASS → FAIL → PASS**). Seluruh file `.diff` asli, log kegagalan aktual, "
        "dan bukti `REPAIR_DIFF_BYTES = 0` tersimpan di `PR-01/evidence/mutations/`."
    ))
    mut_summary = [
        ["`MUT-00`", "CH00 `and_gate.sv`", "Ubah `&` menjadi `|`", "`FAIL a=0 b=1 y=1 expected=0`", "0 byte", "PASS"],
        ["`MUT-04`", "CH04 `edurv32_alu.sv`", "Hapus `+ {32'b0, subtract}`", "3/3 SUB off-by-one (`r=0xFFFFFFFF, c=0`)", "0 byte", "PASS"],
        ["`MUT-05`", "CH05 `edurv32_regfile.sv`", "Hapus guard `waddr_i != 5'd0`", "`read_port1(0) = 0xDEADBEEF != 0`", "0 byte", "PASS"],
        ["`MUT-06`", "CH06 `edurv32_alu_decode.sv`", "Ubah `ALU_SUB` menjadi `ALU_ADD`", "`0x40C283B3`: `obs=0 (ADD), exp=1 (SUB)`", "0 byte", "PASS"],
    ]
    parts.append(make_table(["ID", "Target RTL", "Cacat yang Disuntik", "Divergensi Pertama Aktual", "Repair Diff", "Siklus"], mut_summary, col_weights=[10, 22, 24, 28, 9, 7], font_size=13))

    for mid, dfile, lfile in [
        ("MUT-00 (CH00 — AND menjadi OR)", "evidence/mutations/MUT-00_ch00_and_to_or.diff", "evidence/mutations/MUT-00_ch00_fail.log"),
        ("MUT-04 (CH04 — Lupa +1 pada SUB)", "evidence/mutations/MUT-04_ch04_forgot_sub_plus1.diff", "evidence/mutations/MUT-04_ch04_fail.log"),
        ("MUT-05 (CH05 — x0 Writable)", "evidence/mutations/MUT-05_ch05_writable_x0.diff", "evidence/mutations/MUT-05_ch05_fail.log"),
        ("MUT-06 (CH06 — SUB Alias ke ADD)", "evidence/mutations/MUT-06_ch06_ignore_funct7_sub.diff", "evidence/mutations/MUT-06_ch06_fail.log"),
    ]:
        parts.append(heading(f"3.{['00','04','05','06'].index(mid[4:6])+1} {mid}", 3))
        parts.append(code_block(read_text(dfile), title=f"Defect Patch Eksak ({dfile})", font_size=13))
        parts.append(code_block(read_text(lfile), title=f"Cuplikan Log Kegagalan & Pemulihan ({lfile})", font_size=13))

    parts.append(code_block(read_text("evidence/mutations/repair_diff_bytes.txt"), title="Ringkasan Bukti Pemulihan (REPAIR_DIFF_BYTES = 0)", font_size=13))
    parts.append(page_break())

    # ==================== FORMAL EVIDENCE RECORDS (EV-D1-00 .. EV-D1-06) ====================
    parts.append(heading("4. Engineering Evidence Records Formal (`EV-D1-00` – `EV-D1-06`)", 1))
    cards = [
        ("EV-D1-00 (`PR-D1.00` / Bab 0) — Baseline Environment & AND-Gate PASS–FAIL–PASS", [
            ("Test ID / Req ID", "`EV-D1-00` (Bab 0.5–0.6)", "Core / Block Rev", "`CH00/rtl/and_gate.sv` (`0-byte diff`)"),
            ("Input / Seed", "Exhaustive 4 kombinasi (`00..11`)", "Simulator & Ver", "Python `3.13.0`; SV `OPEN/NOT RUN`"),
            ("Command Repro", "`python run_all_python_verification.py`", "Status", "PASS (Python) / OPEN"),
        ], [
            ("Expected Signature", "Clean: `0,0,0,1`; MUT-00 OR: FAIL di `a=0,b=1`; Repaired: PASS"),
            ("Observed Signature", "Clean PASS -> MUT-00 `FAIL a=0 b=1 y=1 expected=0` -> Repaired PASS (`REPAIR_DIFF_BYTES=0`)"),
            ("Injected Defect", "`MUT-00`: `assign y_o = a_i | b_i;` (`evidence/mutations/MUT-00_ch00_and_to_or.diff`)"),
            ("Reviewer", "Muhammad Fahmi / Cross-Review: ________________________"),
            ("What is proven", "Rantai reproduksi Python lokal, pencatatan versi tool, manifest SHA-256, dan sensitivitas tes AND-gate terhadap mutan OR."),
            ("What is NOT proven", "Kompilasi `iverilog -g2012`, simulasi `vvp`, waveform `gtkwave`, dan reproduksi bersih di mesin terpisah."),
        ]),
        ("EV-D1-01 (`PR-D1.01` / Bab 1) — Bits, Representation, Logic Unit & Bitfield Inspector", [
            ("Test ID / Req ID", "`EV-D1-01` (NB01, RTL01, ISA01)", "Core / Block Rev", "`logic_unit`, `mask_unit_32`, `bitfield_mask`"),
            ("Input / Seed", "Seed `20260101` (120 PRNG 32-bit + 3 ISA)", "Simulator & Ver", "Python `3.13.0`; SV `OPEN/NOT RUN`"),
            ("Command Repro", "`python CH01/model/ch01_models.py`", "Status", "PASS (Python) / OPEN"),
        ], [
            ("Expected Signature", "`NML=NMH=0.4V`, `-13=0xF3`, `sext(12'hFFD)=0xFFFFFFFD`, 120/120 Bitfield cocok"),
            ("Observed Signature", "120/120 clean PASS; mutan mask 16-bit gagal di **117/120** vektor; mutan `xor=a|b` gagal di `1,1`"),
            ("Injected Defect", "Wrong signed threshold (`[8..15]`), `xor->or`, mask op error, 16-bit mask truncation"),
            ("Reviewer", "Muhammad Fahmi / Cross-Review: ________________________"),
            ("What is proven", "Konversi eksak biner/hex/signed/unsigned, wraparound, tabel kebenaran, ekstraksi field 32-bit & sensitivitas defect."),
            ("What is NOT proven", "Timing delay fisik transistor, noise margin analog riil, kompilasi/simulasi RTL di EDA."),
        ]),
        ("EV-D1-02 (`PR-D1.02` / Bab 2) — Combinational Library & Instruction Field Router", [
            ("Test ID / Req ID", "`EV-D1-02` (NB02, RTL02, ISA02)", "Core / Block Rev", "`edurv32_instruction_field_router.sv` + lib"),
            ("Input / Seed", "256 pola Prio8; 32 idx Dec; 128 baris Router", "Simulator & Ver", "Python `3.13.0`; SV `OPEN/NOT RUN`"),
            ("Command Repro", "`python CH02/model/ch02_models.py`", "Status", "PASS (Python) / OPEN"),
        ], [
            ("Expected Signature", "One-hot saat `en=1`, DAG serial `300ps` vs balanced `200ps`, illegal `sel=11 -> zero + flag`"),
            ("Observed Signature", "256/256 PrioEnc8, 12 pasangan beda signed/unsigned, 128 baris CSV Router, SOP counterexample `(0,0,1)`"),
            ("Injected Defect", "Decoder off-by-one, alias `31->30`, reversed priority (`00000011`), swapped `rs1/rs2`"),
            ("Reviewer", "Muhammad Fahmi / Cross-Review: ________________________"),
            ("What is proven", "Kontrak deterministik input-sekarang, kebijakan illegal selector (`ADR-CH02-001`), estimasi kedalaman logika konseptual."),
            ("What is NOT proven", "Eliminasi glitch fisik, STA/timing sintesis Yosys, simulasi SystemVerilog."),
        ]),
        ("EV-D1-03 (`PR-D1.03` / Bab 3) — Sequential State & Control Sequencer", [
            ("Test ID / Req ID", "`EV-D1-03` (NB3, RTL3, ISA3)", "Core / Block Rev", "`edurv32_control_sequencer.sv` + lib"),
            ("Input / Seed", "9 skenario + illegal `99` + sweep width 2–8", "Simulator & Ver", "Python `3.13.0`; SV `OPEN/NOT RUN`"),
            ("Command Repro", "`python CH03/model/ch03_models.py`", "Status", "PASS (Python) / OPEN"),
        ], [
            ("Expected Signature", "`IDLE->LOAD->EXEC->DONE->IDLE` (Moore); reset/illegal -> `IDLE`; timing edukasi `2160 ps`"),
            ("Observed Signature", "9/9 skenario PASS (Gambar 4 Panel A); 3/3 mutan terdeteksi; `f_max_ideal = 462.96 MHz`"),
            ("Injected Defect", "`missing_transition`, `reversed_output`, `wrong_edge_model`"),
            ("Reviewer", "Muhammad Fahmi / Cross-Review: ________________________"),
            ("What is proven", "Semantik transisi state diskret, pemulihan illegal state, prioritas reset, aritmatika timing edukasi."),
            ("What is NOT proven", "Perilaku analog metastabilitas, nilai MTBF silikon riil, STA, lint/simulasi SV & GTKWave VCD."),
        ]),
        ("EV-D1-04 (`PR-D1.04` / Bab 4) — Frozen 32-Bit ALU Release Candidate", [
            ("Test ID / Req ID", "`EV-D1-04` (HDS-ALU)", "Core / Block Rev", "`edurv32_alu.sv` (**FROZEN**, `0-byte diff`)"),
            ("Input / Seed", "Seed `20260401` — **1.316 vektor**", "Simulator & Ver", "Python `3.13.0`; SV `OPEN/NOT RUN`"),
            ("Command Repro", "`python CH04/model/alu_model.py`", "Status", "PASS (Python) / OPEN"),
        ], [
            ("Expected Signature", "10 operasi cocok Tabel 4.8; `A..F -> r=0, ill=1`; 4 kelas `(carry, overflow)` terpisah"),
            ("Observed Signature", "1.316/1.316 PASS; **8/8 mutan wajib terdeteksi**; `MUT-04` diff & fail log terlampir"),
            ("Injected Defect", "8 mutan: `broken_carry`, `forgot_sub_plus1` (`MUT-04`), `carry_as_overflow`, `slt_as_unsigned`, `sra_as_srl`, `unbounded_shift`, `alias_sub_to_add`, `remove_illegal_default`"),
            ("Reviewer", "Muhammad Fahmi / Cross-Review: ________________________"),
            ("What is proven", "Ketepatan aritmatika 32-bit, pemisahan carry/overflow/borrow, shift `b[4:0]`, signedness SLT/SRA, safe default illegal."),
            ("What is NOT proven", "Kompilasi `iverilog`, sintesis bebas latch Yosys, STA/Fmax fisik ALU."),
        ]),
        ("EV-D1-05 (`PR-D1.05` / Bab 5) — Frozen 32×32 Register File & RF–ALU Slice", [
            ("Test ID / Req ID", "`EV-D1-05` (HDS-RF-001..012)", "Core / Block Rev", "`edurv32_regfile.sv` (**FROZEN**, `0-byte diff`)"),
            ("Input / Seed", "Seed `20260501` — 1.000 siklus + 13 RF-ALU", "Simulator & Ver", "Python `3.13.0`; SV `OPEN/NOT RUN`"),
            ("Command Repro", "`python CH05/model/regfile_model.py`", "Status", "PASS (Python) / OPEN"),
        ], [
            ("Expected Signature", "`x0==0` kebal tulis; no reset `x1..x31`; collision OLD->NEW; 32/32 indeks tercakup"),
            ("Observed Signature", "1.000/1.000 PASS (`32/32` idx, `coll_r1=17, coll_r2=17, coll_both=1, write_x0=15`); **6/6 mutan**"),
            ("Injected Defect", "6 mutan: `writable_x0` (`MUT-05`), `port2_uses_raddr1`, `ignore_we`, `waddr_off_by_one`, `wrong_collision`, `mask_unknown_as_zero`"),
            ("Reviewer", "Muhammad Fahmi / Cross-Review: ________________________"),
            ("What is proven", "Invarian `x0`, independensi 2 port baca, semantik collision (`ADR-RF-002`), integrasi bersih dengan ALU frozen Bab 4."),
            ("What is NOT proven", "Eksekusi SVA `edurv32_regfile_sva.sv` di simulator SV, inferensi SRAM/BRAM fisik."),
        ]),
        ("EV-D1-06 (`PR-D1.06` / Bab 6) — Frozen Instruction Decode & Word-to-ALU", [
            ("Test ID / Req ID", "`EV-D1-06` (HDS-DEC-001..015)", "Core / Block Rev", "`fields`, `imm_gen`, `alu_decode` (**FROZEN**)"),
            ("Input / Seed", "Seed `20260601` — 200 RT + 10 word + 7 ALU", "Simulator & Ver", "Python `3.13.0`; SV/GNU `OPEN/NOT RUN`"),
            ("Command Repro", "`python CH06/model/decode_model.py`", "Status", "PASS (Python) / OPEN"),
        ], [
            ("Expected Signature", "`0x00C283B3` (`x5=7, x12=11`) -> `alu_result=18`; `0x40C283B3 -> SUB (-4)`; B/J `imm[0]=0`"),
            ("Observed Signature", "200/200 round-trip PASS; 7/7 end-to-end word->ALU PASS; **9/9 mutan wajib terdeteksi** (`MUT-06` diff terlampir)"),
            ("Injected Defect", "9 mutan: `rs1_from_24_20`, `wrong_rd_slice`, `ignore_funct7_f3_000` (`MUT-06`), `sra_as_srl`, `drop_b_inst7`, `forget_bj_zero`, `zero_extend_imm`, `accept_bad_slli`, `mark_load_illegal`"),
            ("Reviewer", "Muhammad Fahmi / Cross-Review: ________________________"),
            ("What is proven", "Ekstraksi field stabil, rekonstruksi immediate I/S/B/U/J, legalitas OP/OP-IMM tanpa `SUBI`, pemetaan ke ALU frozen Bab 4."),
            ("What is NOT proven", "Writeback `rd`, operand MUX `OP-IMM` (Bab 8–9), cross-check `riscv64-unknown-elf-objdump`, simulasi SV."),
        ]),
    ]
    for ctitle, p4, wr in cards:
        parts.append(evidence_card(ctitle, p4, wr))
    parts.append(page_break())

    # ==================== REQUIREMENTS, HDS, ADR, RTM ====================
    parts.append(heading("5. Baseline Requirements, HDS, ADR, Change Control & RTM", 1))
    for stitle, srel in [
        ("5.1 Hardware Design Specifications (`HDS_CH00_CH06.md`)", "requirements/HDS_CH00_CH06.md"),
        ("5.2 Architecture Decision Records (`ADR_LOG.md`)", "requirements/ADR_LOG.md"),
        ("5.3 Change Control & Interface Freeze", "requirements/CHANGE_CONTROL.md"),
        ("5.4 Requirements Traceability Matrix (RTM)", "requirements/RTM_CH00_CH06.md"),
    ]:
        parts.append(heading(stitle, 2))
        parts.append(md_to_ooxml(read_text(srel), heading_offset=2, skip_first_h1=True))
    parts.append(page_break())

    # ==================== DETAIL BAB 0 - 6 RINGKAS & CONFIDENCE CHECKS ====================
    parts.append(heading("6. Ringkasan Tugas, Latihan (`NB`/`RTL`/`ISA`) & Confidence Check Bab 0–6", 1))
    for ch_id, ch_title in [
        ("CH00", "Bab 0 — Before We Build a Processor (`PR-D1.00`)"),
        ("CH01", "Bab 1 — Bits Become Hardware (`PR-D1.01`)"),
        ("CH02", "Bab 2 — Combinational Logic (`PR-D1.02`)"),
        ("CH03", "Bab 3 — Sequential Logic (`PR-D1.03`)"),
        ("CH04", "Bab 4 — Arithmetic Logic Unit (`PR-D1.04`)"),
        ("CH05", "Bab 5 — Register File 32×32 (`PR-D1.05`)"),
        ("CH06", "Bab 6 — Instruction Encoding & Decode (`PR-D1.06`)"),
    ]:
        parts.append(heading(ch_title, 2))
        parts.append(md_to_ooxml(read_text(f"{ch_id}/README.md"), heading_offset=2, skip_first_h1=True))
        parts.append(heading(f"Engineering Confidence Check — {ch_id}", 3))
        parts.append(md_to_ooxml(read_text(f"{ch_id}/{ch_id}_confidence_check.md"), heading_offset=3, skip_first_h1=True))
    parts.append(page_break())

    # ==================== GATE H1 SIGN-OFF, OPEN LEDGER, DEFENSE ====================
    parts.append(heading("7. Gate Hari 1 Sign-Off, Rubrik 100 Poin & OPEN/NOT RUN Ledger", 1))
    parts.append(md_to_ooxml(read_text("final/GATE_HARI_01_SUMMARY.md"), heading_offset=1, skip_first_h1=True))
    parts.append(heading("7.3 OPEN / NOT RUN Ledger", 2))
    parts.append(md_to_ooxml(read_text("final/OPEN_NOT_RUN_LEDGER.md"), heading_offset=2, skip_first_h1=True))
    parts.append(heading("7.4 Catatan Demonstrasi Individual (Tanpa AI)", 2))
    parts.append(md_to_ooxml(read_text("final/DEMONSTRATION_NOTES.md"), heading_offset=2, skip_first_h1=True))
    parts.append(heading("7.5 Lembar Sign-Off Gate Hari 1", 2))
    parts.append(make_table(
        ["Item Sign-Off", "Catatan & Persetujuan"],
        [
            ["Status Gate H1 (Model Python & Oracle)", "[ X ] **PASS** — 7/7 Bab, oracle independen, 25+ mutan, `0x00C283B3 -> 18`, 4 patch `.diff` `0-byte repair`"],
            ["Status Gate H1 (Simulasi SV / EDA / VCD)", "[ X ] **`OPEN/NOT RUN`** — `iverilog`, `vvp`, `verilator`, `yosys`, `gtkwave`, `riscv-gnu-toolchain` belum terpasang lokal"],
            ["Peserta / Implementer", "**PR-01 — Muhammad Fahmi**  |  Tanggal: 30 Desember 2026"],
            ["Instructor / Independent Reviewer", "Nama: ____________________________  |  Paraf / Tanggal: _______________________"],
        ],
        col_weights=[34, 66],
        font_size=15,
    ))
    parts.append(page_break())

    # ==================== LAMPIRAN: TOOL VERSIONS, RTL KUNCI, MANIFEST ====================
    parts.append(heading("Lampiran A. Versi Toolchain Aktual & Kode Sumber RTL Kunci", 1))
    parts.append(code_block(tool_txt, title="evidence/tool_versions.txt (Captured Live)", font_size=13))
    for srel, sdesc in [
        ("CH04/rtl/edurv32_alu.sv", "FROZEN 32-bit ALU (Bab 4)"),
        ("CH05/rtl/edurv32_regfile.sv", "FROZEN 32×32 Register File (Bab 5)"),
        ("CH06/rtl/edurv32_instruction_fields.sv", "FROZEN Field Extractor (Bab 6)"),
        ("CH06/rtl/edurv32_imm_gen.sv", "FROZEN Immediate Generator (Bab 6)"),
        ("CH06/rtl/edurv32_alu_decode.sv", "FROZEN Arithmetic Decoder (Bab 6)"),
    ]:
        parts.append(heading(f"{srel} — {sdesc}", 3))
        parts.append(code_block(read_text(srel), font_size=12))
    parts.append(page_break())

    parts.append(heading("Lampiran B. Evidence Manifest SHA-256 (Snapshot)", 1))
    parts.append(body_p(
        f"Snapshot dari `evidence/MANIFEST_HARI_01.json` (`{manifest['generated_utc']}`, "
        f"Python `{manifest['python_version']}`). Total **{manifest['artifact_count']} file** terverifikasi."
    ))
    man_rows = [[a["path"], f"{a['size_bytes']:,}", a["sha256"][:32] + "..."] for a in manifest["artifacts"]]
    parts.append(make_table(["Path Relatif (PR-01/)", "Ukuran (B)", "SHA-256 (32 hex)"], man_rows, col_weights=[48, 14, 38], font_size=12))

    return "".join(parts)


def build_docx() -> None:
    body_xml = build_body()

    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {body_xml}
    <w:sectPr>
      <w:headerReference w:type="default" r:id="rIdHdr1"/>
      <w:footerReference w:type="default" r:id="rIdFtr1"/>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1000" w:right="1134" w:bottom="1000" w:left="1134" w:header="500" w:footer="500" w:gutter="0"/>
      <w:titlePg/>
    </w:sectPr>
  </w:body>
</w:document>'''

    styles_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault><w:rPr>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
      <w:sz w:val="18"/><w:szCs w:val="18"/>
      <w:color w:val="{TEXT}"/>
    </w:rPr></w:rPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:color w:val="{NAVY}"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:color w:val="{BLUE}"/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:b/><w:color w:val="{TEAL}"/><w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr></w:style>
</w:styles>'''

    header_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p>
    <w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="{BORDER}"/></w:pBdr><w:spacing w:after="50"/></w:pPr>
    <w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:color w:val="{NAVY}"/><w:sz w:val="15"/></w:rPr><w:t>YEKVO  |  RISC-V Processor Design (EduRV-32)</w:t></w:r>
    <w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:color w:val="{MUTED}"/><w:sz w:val="15"/></w:rPr><w:t xml:space="preserve">   —   PR-01 Muhammad Fahmi   |   Hari 01 (Bab 0–6)</w:t></w:r>
  </w:p>
</w:hdr>'''

    footer_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p>
    <w:pPr><w:pBdr><w:top w:val="single" w:sz="6" w:space="4" w:color="{BORDER}"/></w:pBdr><w:jc w:val="right"/></w:pPr>
    <w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:color w:val="{MUTED}"/><w:sz w:val="15"/></w:rPr><w:t xml:space="preserve">PR-01 Muhammad Fahmi  •  No False Readiness  •  Halaman </w:t></w:r>
    <w:fldSimple w:instr="PAGE"><w:r><w:rPr><w:color w:val="{NAVY}"/><w:b/><w:sz w:val="15"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>
    <w:r><w:rPr><w:color w:val="{MUTED}"/><w:sz w:val="15"/></w:rPr><w:t xml:space="preserve"> / </w:t></w:r>
    <w:fldSimple w:instr="NUMPAGES"><w:r><w:rPr><w:color w:val="{NAVY}"/><w:b/><w:sz w:val="15"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>
  </w:p>
</w:ftr>'''

    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
</Types>'''

    root_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>'''

    img_rels = "\n".join(
        f'  <Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{fname}"/>'
        for rid, fname, _ in FIGURES
    )
    doc_rels_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rIdHdr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rIdFtr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
{img_rels}
</Relationships>'''

    core_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
                   xmlns:dc="http://purl.org/dc/elements/1.1/"
                   xmlns:dcterms="http://purl.org/dc/terms/"
                   xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>Laporan Evidence &amp; Deliverable WBS Hari 1 — EduRV-32 (Bab 0-6)</dc:title>
  <dc:creator>Muhammad Fahmi (PR-01)</dc:creator>
  <dc:subject>YEKVO WBS 4 Hari RISC-V Processor Design</dc:subject>
  <dcterms:created xsi:type="dcterms:W3CDTF">{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}</dcterms:created>
</cp:coreProperties>'''

    with zipfile.ZipFile(OUT_DOCX, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", root_rels_xml)
        zf.writestr("docProps/core.xml", core_xml)
        zf.writestr("word/_rels/document.xml.rels", doc_rels_xml)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/header1.xml", header_xml)
        zf.writestr("word/footer1.xml", footer_xml)
        for _, fname, fpath in FIGURES:
            zf.write(fpath, f"word/media/{fname}")

    print(f"Created upgraded Word report: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_docx()
