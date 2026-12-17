#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["python-docx>=1.1"]
# ///
"""
Build a Word (.docx) prototype brief from a prototype's PROTOTYPE.md.

Usage, from the repo root:
    uv run .claude/skills/prototype-doc/scripts/build_doc.py prototypes/<slug>
    python .claude/skills/prototype-doc/scripts/build_doc.py prototypes/<slug>

Options:
    --out PATH        Where to write the .docx
                      (default: prototypes/<slug>/docs/<slug>-brief.docx)
    --template PATH   A .docx whose styles (fonts, colours, logo in header) to use.
                      Default: ../assets/template.docx next to this script, if present.
    --no-log          Leave the "Session log" section out of the document.

Understands the Markdown used in PROTOTYPE.md: front matter, headings,
paragraphs, bullet / numbered / checkbox lists, tables, block quotes,
code blocks, and **bold**, *italic*, `code` and [links](url).
HTML comments (<!-- ... -->) are left out.

Prints the output path, then any warnings about empty or placeholder sections.
Exit code: 0 on success (even with warnings), 1 on error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
except ImportError:
    sys.exit(
        "python-docx is not installed.\n"
        "Install it with:   python -m pip install python-docx\n"
        "or run with uv:    uv run " + " ".join(sys.argv)
    )

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_TEMPLATE = SCRIPT_DIR.parent / "assets" / "template.docx"

ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
HEADER_FILL = "D9E2F3"
ABOUT_TEXT = (
    "This brief records what the prototype is for, what is in and out of scope, "
    "the reasoning behind the approach, the assumptions it relies on, the decisions "
    "made so far and those still to be made. It is generated from PROTOTYPE.md in "
    "the prototype's folder: to change it, edit that file and regenerate."
)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(?:\[([ xX])\]\s*)?(.*)$")
TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?$")
RULE_RE = re.compile(r"^(-{3,}|\*{3,}|_{3,})$")
PLACEHOLDER_RE = re.compile(r"<[^<>\n]{2,80}>")
ID_RE = re.compile(r"^[A-Z]{1,2}\d+$")
INLINE_RE = re.compile(
    r"(\*\*[^*]+?\*\*"                     # **bold**
    r"|__[^_]+?__"                         # __bold__
    r"|`[^`]+`"                            # `code`
    r"|\[[^\]]+\]\([^)\s]+\)"              # [label](url)
    r"|(?<![\w*])\*(?![\s*])[^*]+?\*(?!\w)"  # *italic*
    r"|(?<![\w_])_(?![\s_])[^_]+?_(?!\w))"   # _italic_
)


# --------------------------------------------------------------------------- parsing

def split_front_matter(text: str) -> tuple[dict, str]:
    """Return (metadata, body). Front matter is simple `key: value` lines between --- fences."""
    meta: dict[str, str] = {}
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for end in range(1, len(lines)):
            if lines[end].strip() == "---":
                for line in lines[1:end]:
                    if ":" in line and not line.lstrip().startswith("#"):
                        key, value = line.split(":", 1)
                        meta[key.strip().lower()] = value.strip().strip("\"'")
                return meta, "\n".join(lines[end + 1:])
    return meta, text


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line)]


def parse_blocks(text: str) -> list[tuple]:
    """Turn Markdown into a flat list of blocks:
    ("heading", level, text) | ("para", text) | ("quote", text) | ("code", text)
    | ("table", rows) | ("list", items)
    """
    lines = text.splitlines()
    blocks: list[tuple] = []
    para: list[str] = []

    def flush() -> None:
        if para:
            blocks.append(("para", " ".join(s.strip() for s in para)))
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            flush()
            i += 1
            continue

        if stripped.startswith("```"):
            flush()
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            blocks.append(("code", "\n".join(code)))
            i += 1
            continue

        m = HEADING_RE.match(stripped)
        if m:
            flush()
            blocks.append(("heading", len(m.group(1)), m.group(2)))
            i += 1
            continue

        if stripped.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_line = lines[i].strip()
                if not TABLE_SEP_RE.match(row_line):
                    rows.append(split_row(row_line))
                i += 1
            blocks.append(("table", rows))
            continue

        if RULE_RE.match(stripped):
            flush()
            i += 1
            continue

        if stripped.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip())
                i += 1
            blocks.append(("quote", " ".join(quote)))
            continue

        if LIST_RE.match(line):
            flush()
            items: list[dict] = []
            indents: list[int] = []
            while i < len(lines):
                m = LIST_RE.match(lines[i])
                if m:
                    indent = len(m.group(1).expandtabs(4))
                    while indents and indent < indents[-1]:
                        indents.pop()
                    if not indents or indent > indents[-1]:
                        indents.append(indent)
                    marker, check, body = m.group(2), m.group(3), m.group(4)
                    kind = "check" if check is not None else ("number" if marker[0].isdigit() else "bullet")
                    items.append({
                        "level": min(len(indents) - 1, 2),
                        "kind": kind,
                        "checked": bool(check and check.lower() == "x"),
                        "marker": marker,
                        "text": body.strip(),
                    })
                    i += 1
                elif lines[i].strip() and lines[i][:1] in (" ", "\t") and items:
                    items[-1]["text"] += " " + lines[i].strip()   # wrapped continuation line
                    i += 1
                else:
                    break
            blocks.append(("list", items))
            continue

        para.append(stripped)
        i += 1

    flush()
    return blocks


# --------------------------------------------------------------------------- checks

def has_words(text: str) -> bool:
    text = PLACEHOLDER_RE.sub("", text)
    text = re.sub(r"\bM\d+:?", "", text)
    return bool(re.search(r"[A-Za-z]{2,}", text))


def meaningful_rows(rows: list[list[str]]) -> list[list[str]]:
    """Data rows (after the header) with real content beyond an ID like A1 or D2."""
    keep = []
    for row in rows[1:]:
        cells = [c for c in row if not ID_RE.match(c.strip())]
        if any(has_words(c) for c in cells):
            keep.append(row)
    return keep


def block_has_content(block: tuple) -> bool:
    kind = block[0]
    if kind in ("para", "quote", "code"):
        return has_words(block[1])
    if kind == "list":
        return any(has_words(item["text"]) for item in block[1])
    if kind == "table":
        return bool(meaningful_rows(block[1]))
    return False


def find_warnings(blocks: list[tuple], raw_body: str) -> list[str]:
    warnings = []
    section, content = None, False
    for block in blocks + [("heading", 2, None)]:
        if block[0] == "heading" and block[1] <= 2:
            if section and not content:
                warnings.append(f"Section '{section}' looks empty.")
            section, content = block[2], False
        elif block[0] == "heading":
            continue
        elif block_has_content(block):
            content = True
    leftovers = sorted(set(PLACEHOLDER_RE.findall(raw_body)))
    if leftovers:
        shown = ", ".join(leftovers[:8]) + (" ..." if len(leftovers) > 8 else "")
        warnings.append(f"Unfilled placeholders: {shown}")
    return warnings


# --------------------------------------------------------------------------- rendering

def style_or(doc, name: str, fallback: str = "Normal"):
    try:
        return doc.styles[name]
    except KeyError:
        return doc.styles[fallback]


def add_inline(paragraph, text: str, bold: bool = False, size=None) -> None:
    for part in INLINE_RE.split(text):
        if not part:
            continue
        run_text, is_bold, italic, mono = part, bold, False, False
        if len(part) > 4 and part[:2] in ("**", "__") and part.endswith(part[:2]):
            run_text, is_bold = part[2:-2], True
        elif len(part) > 2 and part[0] == "`" and part[-1] == "`":
            run_text, mono = part[1:-1], True
        elif part.startswith("[") and "](" in part:
            label, url = re.match(r"\[([^\]]+)\]\(([^)\s]+)\)", part).groups()
            run_text = label if label == url or not url.startswith(("http", "mailto:")) else f"{label} ({url})"
        elif len(part) > 2 and part[0] in "*_" and part[-1] == part[0]:
            run_text, italic = part[1:-1], True
        run = paragraph.add_run(run_text)
        run.bold = is_bold or None
        run.italic = italic or None
        if mono:
            run.font.name = "Consolas"
        if size:
            run.font.size = size


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def repeat_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def add_table(doc, rows: list[list[str]]) -> None:
    data = meaningful_rows(rows)
    if not rows or not data:
        p = doc.add_paragraph()
        p.add_run("None recorded yet.").italic = True
        return
    rows = [rows[0]] + data
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=0, cols=ncols)
    table.style = style_or(doc, "Table Grid")
    for r_index, row in enumerate(rows):
        cells = table.add_row().cells
        for c_index in range(ncols):
            text = row[c_index] if c_index < len(row) else ""
            add_inline(cells[c_index].paragraphs[0], text, bold=(r_index == 0), size=Pt(9.5))
            if r_index == 0:
                shade(cells[c_index], HEADER_FILL)
    repeat_header(table.rows[0])
    set_column_widths(doc, table, rows, ncols)
    doc.add_paragraph()


def set_column_widths(doc, table, rows: list[list[str]], ncols: int) -> None:
    """Narrow ID / date / rating columns, share the rest by how much text each column holds."""
    section = doc.sections[0]
    total = section.page_width - section.left_margin - section.right_margin
    weights = []
    for c in range(ncols):
        cells = [r[c] if c < len(r) else "" for r in rows]
        longest = max(len(x) for x in cells)
        average = sum(len(x) for x in cells[1:]) / max(len(cells) - 1, 1)
        longest_word = max((len(word) for x in cells for word in x.split()), default=1)
        weights.append(max(min(longest * 0.4 + average * 0.6, 60), longest_word + 3))
    scale = total / sum(weights)
    table.autofit = False
    for c, w in enumerate(weights):
        width = int(w * scale)
        for row in table.rows:
            row.cells[c].width = width


def add_list(doc, items: list[dict]) -> None:
    for item in items:
        if not item["text"]:
            continue
        level = item["level"]
        if item["kind"] == "bullet":
            name = "List Bullet" if level == 0 else f"List Bullet {level + 1}"
            if name not in doc.styles:
                name = "List Bullet"
            if name in doc.styles:
                p = doc.add_paragraph(style=doc.styles[name])
            else:  # custom template without list styles
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.75 * (level + 1))
                p.add_run("• ")
            add_inline(p, item["text"])
        else:
            prefix = ("☑ " if item["checked"] else "☐ ") if item["kind"] == "check" else f"{item['marker']} "
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75 * (level + 1))
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.space_after = Pt(2)
            p.add_run(prefix)
            add_inline(p, item["text"])


def add_page_number(paragraph) -> None:
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    text = OxmlElement("w:t")
    text.text = "1"
    run.append(text)
    fld.append(run)
    paragraph._p.append(fld)


def apply_default_look(doc) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Calibri")
    for name in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        if name in doc.styles:
            doc.styles[name].font.color.rgb = ACCENT
            doc.styles[name].font.name = "Calibri"
    for section in doc.sections:
        section.left_margin = section.right_margin = Cm(2.2)
        section.top_margin = section.bottom_margin = Cm(2.0)


def drop_section(blocks: list[tuple], title: str) -> list[tuple]:
    out, skipping = [], False
    for block in blocks:
        if block[0] == "heading" and block[1] <= 2:
            skipping = block[2].strip().lower() == title.lower()
        if not skipping:
            out.append(block)
    return out


def build(md_path: Path, out_path: Path, template: Path | None, include_log: bool) -> list[str]:
    raw = md_path.read_text(encoding="utf-8-sig")
    meta, body = split_front_matter(raw)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    blocks = parse_blocks(body)

    # The first H1 is the title; the cover shows it, so leave it out of the body.
    first_h1 = next((b for b in blocks if b[0] == "heading" and b[1] == 1), None)
    if first_h1:
        blocks.remove(first_h1)
    title = meta.get("title") or (first_h1[2] if first_h1 else md_path.parent.name)
    if PLACEHOLDER_RE.fullmatch(title.strip()):
        title = md_path.parent.name

    warnings = find_warnings(blocks, body + "\n" + "\n".join(meta.values()))
    if not include_log:
        blocks = drop_section(blocks, "Session log")

    doc = Document(str(template)) if template else Document()
    if not template:
        apply_default_look(doc)

    version = meta.get("doc_version", "1") or "1"
    today = dt.date.today().isoformat()

    # Cover block
    doc.add_paragraph(title, style=style_or(doc, "Title"))
    doc.add_paragraph("Prototype brief", style=style_or(doc, "Subtitle"))
    details = [
        ("Owner", meta.get("owner", "TBC")),
        ("Status", meta.get("status", "TBC").capitalize()),
        ("Created", meta.get("created", "TBC")),
        ("Last updated", meta.get("updated", "TBC")),
        ("Document version", version),
        ("Generated", today),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.style = style_or(doc, "Table Grid")
    for label, value in details:
        cells = table.add_row().cells
        add_inline(cells[0].paragraphs[0], label, bold=True, size=Pt(10))
        shade(cells[0], HEADER_FILL)
        add_inline(cells[1].paragraphs[0], value, size=Pt(10))
        cells[0].width, cells[1].width = Cm(4.5), Cm(12)
    about = doc.add_paragraph()
    about.paragraph_format.space_before = Pt(12)
    run = about.add_run(ABOUT_TEXT)
    run.italic = True
    run.font.size = Pt(9.5)

    # Body
    for block in blocks:
        kind = block[0]
        if kind == "heading":
            level = 1 if block[1] <= 2 else min(block[1] - 1, 3)
            doc.add_heading(block[2], level=level)
        elif kind == "para":
            add_inline(doc.add_paragraph(), block[1])
        elif kind == "quote":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1)
            add_inline(p, block[1])
            for r in p.runs:
                r.italic = True
        elif kind == "code":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            run = p.add_run(block[1])
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        elif kind == "table":
            add_table(doc, block[1])
        elif kind == "list":
            add_list(doc, block[1])

    # Footer: "<title> · Prototype brief v<n> · Page <n>"
    footer = doc.sections[0].footer.paragraphs[0]
    footer_run = footer.add_run(f"{title} · Prototype brief v{version} · Page ")
    footer_run.font.size = Pt(8.5)
    add_page_number(footer)

    doc.core_properties.title = f"{title} – Prototype brief"
    doc.core_properties.author = meta.get("owner", "")
    doc.core_properties.subject = "Prototype brief"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        doc.save(str(out_path))
    except PermissionError:
        sys.exit(f"Could not write {out_path} - is it open in Word? Close it and try again.")
    return warnings


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Build a Word prototype brief from PROTOTYPE.md")
    parser.add_argument("prototype", help="prototype folder (prototypes/<slug>) or path to its PROTOTYPE.md")
    parser.add_argument("--out", help="output .docx path")
    parser.add_argument("--template", help="a .docx to take styles from")
    parser.add_argument("--no-log", action="store_true", help="leave out the Session log section")
    args = parser.parse_args()

    target = Path(args.prototype)
    md_path = target / "PROTOTYPE.md" if target.is_dir() else target
    if not md_path.is_file():
        sys.exit(f"Could not find {md_path}")

    meta, _ = split_front_matter(md_path.read_text(encoding="utf-8-sig"))
    slug = meta.get("slug", "")
    if not slug or PLACEHOLDER_RE.fullmatch(slug):
        slug = md_path.parent.name
    out_path = Path(args.out) if args.out else md_path.parent / "docs" / f"{slug}-brief.docx"

    template = Path(args.template) if args.template else (DEFAULT_TEMPLATE if DEFAULT_TEMPLATE.is_file() else None)
    if template and not template.is_file():
        sys.exit(f"Template not found: {template}")

    warnings = build(md_path, out_path, template, include_log=not args.no_log)
    print(f"Wrote {out_path}")
    for w in warnings:
        print(f"WARNING: {w}")


if __name__ == "__main__":
    main()
