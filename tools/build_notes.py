"""Build notes.json from notes/*.md.

Each note file:
---
title: ...            widget line 1 (for a question card: the question)
type: 三角 | 平面向量 | ...   category in the library
core: ...             widget line 2 (question card: the rest of the question)
kind: Q | D           Q = question card, D = read directly
---
markdown body; math in $...$ (KaTeX), [紅]...[/] for red text

Math is rendered to HTML here (tools/render_math.js, needs node), so the app only shows
finished HTML. Any formula KaTeX cannot read stops the build.

The note id is the file name without the leading number and extension,
so renumbering files never resets reading progress.
"""
import hashlib
import json
import pathlib
import re
import subprocess
import sys

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
OUT = ROOT / "notes.json"
REQUIRED = ("title", "type", "core", "kind")
MATH = re.compile(r"\$([^$]+?)\$")


def render_all(texs):
    if not texs:
        return []
    r = subprocess.run(["node", str(ROOT / "tools" / "render_math.js")], input=json.dumps(texs),
                       capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)


def parse(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    for key in REQUIRED:
        if not meta.get(key):
            raise ValueError(f"{path.name}: missing '{key}'")
    note_id = re.sub(r"^\d+-", "", path.stem)
    body = m.group(2)
    texs = MATH.findall(body)
    # Keep formulas away from Markdown; the rendered HTML goes back in afterwards.
    counter = iter(range(len(texs)))
    body = MATH.sub(lambda mm: f"@@M{next(counter)}@@", body)
    body = re.sub(r"\[紅\](.*?)\[/\]", r'<span class="red">\1</span>', body)
    body = re.sub(r"^( +)", lambda s: s.group(1) * 2, body, flags=re.M)
    html = markdown.markdown(body, extensions=["tables", "sane_lists"])
    return note_id, meta, html, texs


TITLE_MAX = 15  # widget title: one line, shrinks down to 18sp
CORE_MAX = 50  # widget summary: 3 lines at 16sp


def width(text):
    """Display width in Chinese characters: ASCII counts as half."""
    return sum(0.5 if ord(ch) < 128 else 1 for ch in text)


def main():
    files = sorted(NOTES_DIR.glob("*.md"))
    parsed = [parse(p) for p in files]
    all_tex = sorted({t for *_, texs in parsed for t in texs})
    rendered = dict(zip(all_tex, render_all(all_tex)))
    bad = [(t, r["error"]) for t, r in rendered.items() if "error" in r]
    if bad:
        for t, e in bad:
            print(f"math error: ${t}$ -> {e}", file=sys.stderr)
        raise ValueError(f"{len(bad)} formula(s) failed")
    notes = []
    for note_id, meta, html, texs in parsed:
        html = re.sub(r"@@M(\d+)@@", lambda mm: rendered[texs[int(mm.group(1))]]["html"], html)
        if "@@M" in html or "$" in html:
            raise ValueError(f"{note_id}: a formula was not converted")
        notes.append({"id": note_id, "title": meta["title"], "type": meta["type"],
                      "core": meta["core"], "kind": meta["kind"], "html": html})
    for n in notes:
        if width(n["title"]) > TITLE_MAX:
            print(f"warning: {n['id']}: title is {width(n['title']):.0f} wide (max {TITLE_MAX}), will be cut on the widget")
        if width(n["core"]) > CORE_MAX:
            print(f"warning: {n['id']}: core is {width(n['core']):.0f} wide (max {CORE_MAX}), will be cut on the widget")
    ids = [n["id"] for n in notes]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate ids: {sorted(dupes)}")
    body = json.dumps(notes, ensure_ascii=False, sort_keys=True)
    version = hashlib.sha1(body.encode("utf-8")).hexdigest()[:12]
    OUT.write_text(
        json.dumps({"version": version, "notes": notes}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"{len(notes)} notes, {len(all_tex)} formulas -> {OUT.name} (version {version})")


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
