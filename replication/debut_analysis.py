"""Debut-year analysis of Cancellario et al. (Robot pen pals), reimplemented from their Methods.

Methods (preprint, section "The epidemiological perspective"):
 1. identify the year each author published their first letter ("debut year") and count their letters that year;
 2. mark authors with >=3, >=5, >=10 letters in the debut year;
 3. aggregate debutants into pre-LLM (2005–2022) and post-LLM (2023–2025) and compute the proportions;
 4. two-proportion z-test; 95% CI (Wilson); risk ratio.
Authors are identified by normalised name (columns *_norm), any author position counts.

Usage:
  python debut_analysis.py original   -> on their dataset all_letters_modified2.csv (letters with >=10 authors removed)
  python debut_analysis.py ours       -> on data/letters_*.jsonl.gz (our PubMed download 2005–2026)
Output: results/debut_<source>.csv (aggregates only, no names)
"""
import csv, gzip, json, math, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
RES.mkdir(exist_ok=True)
csv.field_size_limit(10**9)


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]+", " ", s).strip()


def load_original():
    f = HERE / "original" / "_Publicly available" / "all_letters_modified2.csv"
    cols = [f"author_{i}_norm" for i in range(1, 10)]
    for r in csv.DictReader(open(f, encoding="utf-8")):
        try:
            y = int(r["year"])
        except ValueError:
            continue
        names = {r[c] for c in cols if r.get(c) and r[c] != "NA"}
        yield y, names, None


def letters():
    """Every PubMed Letter record once. The download queries PubMed month by month and a record matches every month
    its dates fall in, so about 32% of the rows are second copies (1,240,152 rows, 845,661 PMIDs; found by Soroosh
    Tayebi Arasteh, 2026-12-07). Keep the first copy of each PMID."""
    seen = set()
    for f in sorted((HERE / "data").glob("letters_*.jsonl.gz")):
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            if r["pmid"] in seen:
                continue
            seen.add(r["pmid"])
            yield r


def load_ours(key="name"):
    for r in letters():
        try:
            y = int(r["year"])
        except (TypeError, ValueError):
            continue
        au = r["authors"]
        if len(au) >= 10:          # same exclusion as the original dataset
            continue
        if key == "orcid":
            ids = {a["orcid"] for a in au if a.get("orcid")}
        else:
            ids = {norm(f"{a['fore']} {a['last']}") for a in au if a.get("last")}
        yield y, ids, None


def wilson(k, n, z=1.96):
    if n == 0:
        return (0, 0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def rr_ci(k1, n1, k2, n2):
    rr = (k2 / n2) / (k1 / n1)
    se = math.sqrt(1 / k2 - 1 / n2 + 1 / k1 - 1 / n1)
    return rr, math.exp(math.log(rr) - 1.96 * se), math.exp(math.log(rr) + 1.96 * se)


def analyse(records, label, post_start=2023, last_year=None):
    per = defaultdict(Counter)                      # author -> year -> letters
    for y, ids, _ in records:
        for a in ids:
            per[a][y] += 1
    debut = {}
    for a, c in per.items():
        y0 = min(c)
        debut[a] = (y0, c[y0])
    years = sorted({d[0] for d in debut.values()})
    if last_year:
        years = [y for y in years if y <= last_year]
    rows = []
    # by period
    for thr, pre_from in [(3, 2005), (5, 2005), (10, 2005), (3, 2006), (5, 2006), (10, 2006)]:
        pre = [n for (y, n) in debut.values() if pre_from <= y < post_start]
        post = [n for (y, n) in debut.values() if post_start <= y <= (last_year or 9999)]
        k1, n1 = sum(n >= thr for n in pre), len(pre)
        k2, n2 = sum(n >= thr for n in post), len(post)
        rr, lo, hi = rr_ci(k1, n1, k2, n2)
        rows.append({"source": label, "level": f"period_pre{pre_from}", "threshold": thr, "pre_n": n1, "pre_k": k1,
                     "pre_pct": round(100 * k1 / n1, 3), "post_n": n2, "post_k": k2, "post_pct": round(100 * k2 / n2, 3),
                     "rr": round(rr, 2), "rr_lo": round(lo, 2), "rr_hi": round(hi, 2)})
    # by year
    for y in years:
        ns = [n for (yy, n) in debut.values() if yy == y]
        for thr in (3, 5, 10):
            k = sum(n >= thr for n in ns)
            lo, hi = wilson(k, len(ns))
            rows.append({"source": label, "level": "year", "year": y, "threshold": thr, "debutants": len(ns),
                         "k": k, "pct": round(100 * k / len(ns), 3) if ns else 0,
                         "ci_lo": round(100 * lo, 3), "ci_hi": round(100 * hi, 3)})
    return rows, per


def hyper(per, label, min_cell=5):
    """Aggregate counts of hyper-prolific author-years; cells below min_cell are suppressed."""
    rows = []
    years = sorted({y for c in per.values() for y in c})
    for y in years:
        counts = [c[y] for c in per.values() if y in c]
        letters_total = None
        for thr in (20, 50, 100, 200, 500):
            k = sum(n >= thr for n in counts)
            share = sum(n for n in counts if n >= thr)
            rows.append({"source": label, "year": y, "threshold": thr,
                         "authors": k if k >= min_cell else (f"<{min_cell}" if k else 0),
                         "letter_authorships": share if k >= min_cell else ""})
    return rows


def write(rows, name):
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(RES / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader(); w.writerows(rows)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "original"
    if src == "original":
        rows, per = analyse(load_original(), "original_2005_2025-09", last_year=2025)
    elif src == "ours_orcid":
        rows, per = analyse(load_ours("orcid"), "ours_orcid_2005_2026")
    else:
        rows, per = analyse(load_ours("name"), "ours_name_2005_2026")
    write(rows, f"debut_{src}.csv")
    write(hyper(per, src), f"hyper_{src}.csv")
    for r in rows:
        if r["level"].startswith("period"):
            print(r)


if __name__ == "__main__":
    main()
