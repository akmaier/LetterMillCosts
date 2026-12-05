"""Do letters from prolific new correspondents reach Nature-family journals? Aggregates only.
Prolific debutant = name-matched author whose debut year (first PubMed letter) is >= 2023 and who wrote >= 5 letters
in that year. For each year and journal group: all letters, and letters with at least one prolific debutant author."""
import gzip, json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]+", " ", s).strip()
def group(j):
    jl = j.lower()
    if jl.startswith("nature") or jl.startswith("npj") or jl == "scientific reports" or jl.startswith("communications "):
        return "Nature Portfolio"
    if jl in ("lancet",) or jl.startswith("the lancet") or jl.startswith("lancet"):
        return "Lancet family"
    if jl.startswith("jama"):
        return "JAMA Network"
    if "new england journal" in jl:
        return "NEJM"
    if jl.startswith("bmj"):
        return "BMJ"
    return "other"
recs = []
per = defaultdict(Counter)
for f in sorted(D.glob("letters_*.jsonl.gz")):
    for line in gzip.open(f, "rt"):
        r = json.loads(line)
        try: y = int(r["year"])
        except (TypeError, ValueError): continue
        if len(r["authors"]) >= 10: continue
        ids = {norm(f"{a['fore']} {a['last']}") for a in r["authors"] if a.get("last")}
        recs.append((y, group(r["journal"]), ids))
        for a in ids: per[a][y] += 1
prolific = {a for a, c in per.items() if min(c) >= 2023 and c[min(c)] >= 5}
tot, hit = Counter(), Counter()
for y, g, ids in recs:
    if y < 2019 or y > 2026: continue
    tot[(g, y)] += 1
    if ids & prolific: hit[(g, y)] += 1
print("group,year,letters,with_prolific_debutant,share_pct")
for g in ["Nature Portfolio", "NEJM", "Lancet family", "JAMA Network", "BMJ", "other"]:
    for y in range(2019, 2027):
        n, k = tot[(g, y)], hit[(g, y)]
        print(f"{g},{y},{n},{k},{round(100*k/n,2) if n else ''}")
