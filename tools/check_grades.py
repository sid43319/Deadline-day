"""Compare the grades in web/public/data.json with the 80 reviewed signings in research/grade-check.md.

  python tools/check_grades.py [other data.json]
"""
import json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OK = {"good": {"A+", "A", "A-", "B+", "B", "B-"}, "mixed": {"B-", "C+", "C", "C-"}, "bad": {"C-", "D", "F"}}
sys.stdout.reconfigure(encoding="utf8")
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else ROOT / "web/public/data.json", encoding="utf8"))
name = [c["name"] for c in d["clubs"]]
plain = lambda t: "".join(c for c in unicodedata.normalize("NFKD", t) if c.isalnum()).lower()
now = {}
for x in d["deals"]:
    if x[12]:
        now.setdefault((plain(x[0]), x[6]), []).append((plain(name[x[4]]), x[12][0]))
hits, total, missing = {}, {}, []
for line in open(ROOT / "research/grade-check.md", encoding="utf8"):
    c = [x.strip() for x in line.split("|")]
    m = re.match(r"(.+) to (.+), (\d{4})", c[1]) if len(c) > 7 else None
    want = re.match(r"good|mixed|bad", c[4]) if m else None
    if not want:
        continue
    want, grade = want[0], next((g for club, g in now.get((plain(m[1]), int(m[3])), []) if plain(m[2]) in club), None)
    if not grade:
        missing.append(c[1]); continue
    total[want] = total.get(want, 0) + 1
    ok = grade in OK[want]; hits[want] = hits.get(want, 0) + ok
    if grade != c[5]:
        print(f"{c[1]}: {want}, {c[5]} -> {grade}{'' if ok else '  (miss)'}")
print(f"{sum(hits.values())}/{sum(total.values())} agree", {k: f"{hits[k]}/{v}" for k, v in total.items()}, "not graded:", missing)
