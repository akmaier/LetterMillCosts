"""A1b: how OpenAlex types the same Matters Arising items (comments and replies) that Crossref registers as journal-article."""
import csv, json, time, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
rows = list(csv.DictReader(open(D / "ma_enriched.csv")))
types = {}
for i in range(0, len(rows), 50):
    chunk = rows[i:i + 50]
    f = "doi:" + "|".join("https://doi.org/" + r["doi"].lower() for r in chunk)
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": f, "per-page": 50, "select": "doi,type"})
    req = urllib.request.Request(url, headers={"User-Agent": "LetterMillCosts/0.1 (https://github.com/akmaier/LetterMillCosts)"})
    for w in json.load(urllib.request.urlopen(req, timeout=60))["results"]:
        types[w["doi"].lower().replace("https://doi.org/", "")] = w["type"]
    time.sleep(0.5)
c = Counter((r["kind"], types.get(r["doi"].lower(), "not found")) for r in rows)
with open(D / "summary_openalex_types.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["kind", "openalex_type", "n"])
    for (k, t), n in sorted(c.items()):
        w.writerow([k, t, n])
print(dict(c))
