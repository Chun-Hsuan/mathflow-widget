"""Generate notes/*.md from the mistake-review system's math notes and techniques.

python tools/make_notes.py <path to 1312- 錯題複習系統/系統>

Reads 我的筆記.json (the student's own notes), 數學觀念.json (techniques) and
tools/cards.json (which cards exist, merged sources, card kind and widget text).
Run again after editing cards.json; it rewrites every file in notes/.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SYS = pathlib.Path(sys.argv[1])
NOTES = {n["id"]: n for n in json.load(open(SYS / "我的筆記.json", encoding="utf-8"))["notes"]}
TECH = json.load(open(SYS / "數學觀念.json", encoding="utf-8"))["techniques"]
CARDS = json.load(open(ROOT / "tools" / "cards.json", encoding="utf-8"))
# Pure duplicates of the first source: their text is not repeated.
SKIP = {"n26", "技-28", "技-29"}
HEAD = re.compile(r"^[一二三四五六七八九十]+、")


def fix_red(line):
    """[紅]...[/] must open and close on the same line."""
    out, open_ = [], False
    for part in re.split(r"(\[紅\]|\[/\])", line):
        if part == "[紅]":
            if not open_:
                out.append(part)
                open_ = True
        elif part == "[/]":
            if open_:
                out.append(part)
                open_ = False
        else:
            out.append(part)
    if open_:
        out.append("[/]")
    s = "".join(out)
    return re.sub(r"\[紅\]\s*\[/\]", "", s)


def note_md(n):
    imgs = n.get("images") or []
    lines = n["text"].replace("\r\n", "\n").split("\n")
    out = []
    prev_list = False
    for raw in lines:
        line = fix_red(raw.strip())
        if not line:
            prev_list = False
            continue
        mi = re.fullmatch(r"\[圖(\d+)\]", line)
        if mi:
            src = imgs[int(mi.group(1)) - 1]
            out += ["", f'<p class="fig"><img src="{src}" alt=""></p>', ""]
            prev_list = False
            continue
        if HEAD.match(line):
            out += ["", "## " + line, ""]
            prev_list = False
            continue
        if line.startswith("・"):
            if not prev_list:
                out.append("")
            out.append("- " + line[1:].strip())
            prev_list = True
            continue
        if re.match(r"^\d+\.\s", line) or re.match(r"^[①②③④⑤]", line):
            if not prev_list:
                out.append("")
            out.append(line if line[0].isdigit() else "- " + line)
            prev_list = True
            continue
        if line.startswith(("✓", "✗")):
            if not prev_list:
                out.append("")
            out.append("- " + line)
            prev_list = True
            continue
        out += ["", line]
        prev_list = False
    return "\n".join(out).strip() + "\n"


def tech_md(t):
    parts = [f"## 看到\n\n{t['signal']}", f"## 做法\n\n{t['move']}", f"## 為什麼\n\n{t['why']}"]
    if t.get("misconceptions"):
        parts.append("## 常見誤解\n\n" + "\n".join("- " + m for m in t["misconceptions"]))
    return "\n\n".join(parts) + "\n"


# Corrections found by the independent check (12/15) were copied into the
# student's own notes on 12/15, so nothing is left to patch here.
NOTE_FIX = {}
TECH_FIX = {}
# n20 is three topics; cards n20#1..#3 take one part each.
N20_SPLIT = ["旋轉、鏡射：誰乘誰＝什麼，先推，不急著乘", "轉移矩陣"]
N20_POWER = ("・$A$ 是 → $A^2$、$A^3$ 一定是\n"
             "・[紅]$A$ 不是 → $A^2$、$A^3$ 不一定是[/]（$A=-I$ 時 $A^2=I$ 是；$A=2I$ 時不是）\n"
             "・[紅]$A^2$ 是 → $A$ 不一定是[/]（$A=-I$ 時 $A^2=I$ 是，但 $A$ 有負數）\n"
             "・[紅]$A^3$ 是 → $A$ 不一定是[/]（轉 $120^\\circ$ 的矩陣三次回到 $I$，但它有負數）")
# n44's last example is the slope trick: it moves to 技-02.
N44_CUT = "藏起來的樣子"


def fixed_note(nid):
    n = dict(NOTES[nid.split("#")[0]])
    t = n["text"].replace("\r\n", "\n")
    for old, new in NOTE_FIX.get(nid, []):
        assert old in t, (nid, old)
        t = t.replace(old, new)
    if nid.startswith("n20"):
        i1, i2 = t.index(N20_SPLIT[0]), t.index(N20_SPLIT[1])
        start = t.index("次方：", i2)
        t = t[:start] + "次方：\n" + N20_POWER
        t = {"n20#1": t[:i1], "n20#2": t[i1:i2], "n20#3": t[i2:]}[nid]
    if nid == "n44":
        t = t[:t.index(N44_CUT)]
    n["text"] = t
    return n


def fixed_tech(tid):
    t = dict(TECH[tid])
    if tid in TECH_FIX:
        field, old, new = TECH_FIX[tid]
        if field == "misconceptions":
            t[field] = [m.replace(old, new) for m in t[field]]
            assert any(new in m for m in t[field]), tid
        else:
            assert old in t[field], tid
            t[field] = t[field].replace(old, new)
    return t


def source_md(src):
    if src.startswith("技-"):
        md = tech_md(fixed_tech(src))
        if src == "技-02":
            t = NOTES["n44"]["text"].replace("\r\n", "\n")
            ex = t[t.index(N44_CUT) + len(N44_CUT):].strip()
            md += "\n## 例\n\n" + ex + "\n"
        return md
    return note_md(fixed_note(src))


def card_id(srcs):
    s = srcs[0]
    if s.startswith("技-"):
        return "t" + s[2:]
    return s.replace("#1", "").replace("#2", "b").replace("#3", "c")


def main():
    d = ROOT / "notes"
    for f in d.glob("*.md"):
        f.unlink()
    for i, (src, typ, kind, title, core) in enumerate(CARDS, 1):
        srcs = src.split("+")
        body = []
        if kind == "Q":
            body.append(f'<p class="q">{core}</p>\n')
        body.append(source_md(srcs[0]))
        for extra in srcs[1:]:
            if extra in SKIP:
                continue
            label = "解題技巧" if extra.startswith("技-") else "我的筆記"
            body.append(f"## 補充（{label}）\n\n" + source_md(extra))
        front = f"---\ntitle: {title}\ntype: {typ}\ncore: {core}\nkind: {kind}\n---\n"
        (d / f"{i:02d}-{card_id(srcs)}.md").write_text(front + "\n".join(body), encoding="utf-8")
    print(len(CARDS), "notes written")


if __name__ == "__main__":
    main()
