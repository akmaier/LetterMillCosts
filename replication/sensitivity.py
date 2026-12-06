"""Sensitivity checks asked for in the co-author comments on the synopsis (Paula Pérez-Toro, 2026-12-05).
Aggregates only (no names), on our PubMed download (data/letters_*.jsonl.gz).

 1. Same months in every year: only letters dated January-November, so the incomplete December 2026 cannot drive
    the trend. Records without a month are reported and excluded from this check.
 2. Without the >=10-author exclusion that the original dataset applies.
 3. ORCID coverage per year: share of author records (any position, letters with <10 authors) that carry an ORCID.
Debut share = debutants with >=5 (and >=3, >=10) letters in their debut year, name matching, as in debut_analysis.py.
Output: results/sensitivity.csv
"""
import csv, gzip, json
from collections import Counter, defaultdict
from pathlib import Path

from debut_analysis import norm, rr_ci

HERE = Path(__file__).resolve().parent
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def month_of(m):
    if not m:
        return None
    m = str(m).strip().lower()
    if m.isdigit():
        return int(m)
    return MONTHS.get(m[:3])


def records():
    for f in sorted((HERE / "data").glob("letters_*.jsonl.gz")):
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            try:
                y = int(r["year"])
            except (TypeError, ValueError):
                continue
            yield y, month_of(r.get("month")), r["authors"]


def debut_shares(rows, label):
    per = defaultdict(Counter)
    for y, ids in rows:
        for a in ids:
            per[a][y] += 1
    deb = [(min(c), c[min(c)]) for c in per.values()]
    out = []
    for y in range(2015, 2027):
        ns = [n for yy, n in deb if yy == y]
        for thr in (3, 5, 10):
            k = sum(n >= thr for n in ns)
            out.append({"check": label, "year": y, "threshold": thr, "debutants": len(ns),
                        "pct": round(100 * k / len(ns), 3) if ns else ""})
    for thr in (3, 5, 10):
        pre = [n for yy, n in deb if 2006 <= yy <= 2022]
        post = [n for yy, n in deb if 2023 <= yy <= 2026]
        rr, lo, hi = rr_ci(sum(n >= thr for n in pre), len(pre), sum(n >= thr for n in post), len(post))
        out.append({"check": label, "year": "RR 2023-26 vs 2006-22", "threshold": thr,
                    "pct": f"{rr:.2f} ({lo:.2f}-{hi:.2f})"})
    return out


def main():
    jan_nov, all_auth, no_month = [], [], Counter()
    orcid_tot, orcid_has = Counter(), Counter()
    for y, m, au in records():
        ids = {norm(f"{a['fore']} {a['last']}") for a in au if a.get("last")}
        all_auth.append((y, ids))
        if len(au) < 10:
            if m is None:
                no_month[y] += 1
            elif m <= 11:
                jan_nov.append((y, ids))
            for a in au:
                orcid_tot[y] += 1
                orcid_has[y] += bool(a.get("orcid"))
    rows = debut_shares(jan_nov, "jan-nov only (<10 authors)")
    rows += debut_shares(all_auth, "no author-count exclusion")
    for y in range(2005, 2027):
        rows.append({"check": "orcid coverage of author records (<10 authors)", "year": y,
                     "debutants": orcid_tot[y], "pct": round(100 * orcid_has[y] / orcid_tot[y], 2) if orcid_tot[y] else ""})
        rows.append({"check": "letters without month (<10 authors)", "year": y, "debutants": no_month[y]})
    keys = ["check", "year", "threshold", "debutants", "pct"]
    with open(HERE / "results" / "sensitivity.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r.get("threshold") in (5, None) or str(r["year"]).startswith("RR"):
            print(r)


if __name__ == "__main__":
    main()
