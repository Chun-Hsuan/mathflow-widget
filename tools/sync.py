"""Sync the widget with the mistake-review system's math notes.

python -I -X utf8 tools/sync.py [系統資料夾] [--no-push]

1. Lists math notes / techniques that have no card in tools/cards.json yet.
   Those need a card line written by Claude (kind, widget text) before they show up;
   the script stops without changing anything while any are missing.
2. Re-runs make_notes.py, so edits to existing notes are picked up.
3. If notes/ changed: git commit + push (GitHub Actions rebuilds notes.json,
   the phone picks it up on its next sync).
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SYS = pathlib.Path.home() / ("Desktop/應用程式/駱浚鉉's personal document/100 -學業/"
                                     "130 -Anamnesis AI Note/1312- 錯題複習系統/系統")
SKIP_IDS = set()  # notes deliberately left out of the widget


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    push = "--no-push" not in sys.argv
    sysdir = pathlib.Path(args[0]) if args else DEFAULT_SYS
    notes = json.load(open(sysdir / "我的筆記.json", encoding="utf-8"))["notes"]
    techs = json.load(open(sysdir / "數學觀念.json", encoding="utf-8"))["techniques"]
    cards = json.load(open(ROOT / "tools" / "cards.json", encoding="utf-8"))
    used = {s.split("#")[0] for c in cards for s in c[0].split("+")}
    missing = [n["id"] for n in notes if n["subject"] == "數學" and n["id"] not in used]
    missing += [t for t in techs if t not in used]
    missing = [m for m in missing if m not in SKIP_IDS]
    if missing:
        print("沒有卡片，要先在 tools/cards.json 加一行：", ", ".join(missing))
        sys.exit(2)
    subprocess.run([sys.executable, "-I", "-X", "utf8", str(ROOT / "tools" / "make_notes.py"), str(sysdir)],
                   check=True)
    if not git("status", "--porcelain", "--", "notes", "tools/cards.json").strip():
        print("小工具已是最新，不用更新")
        return
    git("add", "notes", "tools/cards.json")
    git("commit", "-m", "同步筆記")
    if push:
        git("push")
        print("已推上 GitHub，手機下次同步就會更新")
    else:
        print("已 commit，沒有推上去（--no-push）")


if __name__ == "__main__":
    main()
