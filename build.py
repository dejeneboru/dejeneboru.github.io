#!/usr/bin/env python3
"""Builds the public Boundseal page from the private repository's vision document.

    python3 build.py

Reads ../boundseal/docs/vision-and-value.md and writes vision.html; fills the contact address into
index.html and vision.html from CONTACT below. The repository stays private, so the public pages
leave out what only applies to someone who can open it: links into the repository and the
"free and open source" claims.

Only the Python standard library is used, and only the Markdown the vision document uses: headings,
paragraphs, bullet and numbered lists, tables, horizontal rules, bold, inline code and links.
"""
import html
import pathlib
import re
import sys

# The one place to set how people reach you, for example "name@example.com".
CONTACT = "dejene.boru@gmail.com"

here = pathlib.Path(__file__).resolve().parent
source = here.parent / "boundseal" / "docs" / "vision-and-value.md"

# Parts of the vision document that do not belong on a public page while the code is private.
DROP_SECTIONS = ["Further reading"]
DROP_PARAGRAPH_PREFIXES = ["**Free and open.**"]
DROP_SENTENCES = [
    "Because the code is open and self-hosted, the provider can read it, test it and keep running it"
    " without us.",
]


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)

    def link(m):
        label, target = m.group(1), m.group(2)
        if re.match(r"^https?://", target):
            return f'<a href="{target}">{label}</a>'
        return label  # links into the private repository: keep the words, drop the link

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    out = ["<div class=\"table\"><table>", "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>", "<tbody>"]
    for r in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


def convert(md):
    lines = md.splitlines()
    out, i, title = [], 0, ""
    para, items, kind = [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            text = " ".join(para)
            if not any(text.startswith(p) for p in DROP_PARAGRAPH_PREFIXES):
                for s in DROP_SENTENCES:
                    text = text.replace(s, "").strip()
                if text:
                    out.append(f"<p>{inline(text)}</p>")
            para = []
        if items:
            tag = "ol" if kind == "ol" else "ul"
            out.append(f"<{tag} class=\"list\">" + "".join(f"<li>{inline(t)}</li>" for t in items) + f"</{tag}>")
            items, kind = [], None

    skipping = False
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^(#{1,3}) (.*)$", line)
        if m:
            flush()
            level, text = len(m.group(1)), m.group(2).strip()
            if level <= 2:
                skipping = any(text.endswith(s) for s in DROP_SECTIONS)
            if skipping:
                i += 1
                continue
            if level == 1:
                title = text
            else:
                text = re.sub(r"^\d+\.\s+", "", text)  # section numbers refer to the document, not the page
                out.append(f"<h{level}>{inline(text)}</h{level}>")
            i += 1
            continue
        if skipping:
            i += 1
            continue
        if line.strip() == "---":
            flush()
            i += 1
            continue
        if line.lstrip().startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows))
            continue
        b = re.match(r"^- (.*)$", line)
        n = re.match(r"^\d+\. (.*)$", line)
        if b or n:
            if para:
                flush()
            new_kind = "ul" if b else "ol"
            if items and kind != new_kind:
                flush()
            kind = new_kind
            items.append((b or n).group(1))
            i += 1
            continue
        if items and line.startswith("   ") or (items and line.startswith("  ") and line.strip()):
            items[-1] += " " + line.strip()
            i += 1
            continue
        if not line.strip():
            flush()
            i += 1
            continue
        if items:
            flush()
        para.append(line.strip())
        i += 1
    flush()
    return title, "\n".join(out)


def contact_block():
    if CONTACT:
        address = html.escape(CONTACT)
        link = f'<a href="mailto:{address}">{address}</a>'
    else:
        link = "<strong>[contact address not set: edit CONTACT in build.py]</strong>"
    return link


def main():
    if not source.exists():
        sys.exit(f"build.py: {source} not found; the boundseal repository must sit next to this folder")
    title, body = convert(source.read_text(encoding="utf-8"))
    page = (here / "vision.template.html").read_text(encoding="utf-8")
    page = page.replace("{{BODY}}", body).replace("{{CONTACT}}", contact_block())
    (here / "vision.html").write_text(page, encoding="utf-8")
    index = (here / "index.template.html").read_text(encoding="utf-8").replace("{{CONTACT}}", contact_block())
    (here / "index.html").write_text(index, encoding="utf-8")
    if not CONTACT:
        print("warning: CONTACT is not set; the pages show a placeholder", file=sys.stderr)
    print(f"built index.html and vision.html from {source.name} ({title})")


if __name__ == "__main__":
    main()
