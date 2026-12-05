"""A1/A2 supporting analysis on the Nature-family Matters Arising listings.

Input: ../data/nature_family_matters_arising_listing.csv — every item that nature.com lists under the article type
"Matters Arising" for nine journals and the years 2016–2026 (comments and replies), read on 2026-12-05 from the
journal pages https://www.nature.com/<journal>/articles?type=matters-arising&year=<year>.

For each item this script asks Crossref (public API) for: the registered work type, the author list, the publication
date, and the reference list. It then
  * classifies the item as COMMENT or REPLY (title "Reply to: ..." / "... et al. reply" / "Reply"),
  * for comments, identifies the commented paper as the first reference in the same journal (DOI prefix), and the
    lag in days between that paper and the comment,
  * writes ../data/ma_enriched.csv and ../data/summary_*.csv.
"""
import csv, datetime, json, re, sys, time, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "data"
UA = "LetterMillCosts/0.1 (research script; https://github.com/akmaier/LetterMillCosts)"
JPREFIX = {"nature": "s41586", "ncomms": "s41467", "nm": "s41591", "natmachintell": "s42256",
           "npjdigitalmed": "s41746", "nathumbehav": "s41562", "nmeth": "s41592", "natbiomedeng": "s41551",
           "srep": "s41598"}


def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (i + 1))
    print("FAIL", url, err, file=sys.stderr)
    return None


def dparts(m):
    for k in ("published-online", "published-print", "issued", "published"):
        dp = (m.get(k) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]:
            p = dp[0] + [1, 1]
            return datetime.date(p[0], p[1] or 1, p[2] or 1)
    return None


def is_reply(title):
    t = title.strip().lower()
    return t.startswith("reply to") or t.startswith("replying to") or bool(re.search(r"\bet al\.? reply\b", t)) \
        or t in ("reply", "authors' reply", "reply to comment")


def main():
    rows = list(csv.DictReader(open(D / "nature_family_matters_arising_listing.csv")))
    cache_p = D / "crossref_cache.json"
    cache = json.load(open(cache_p)) if cache_p.exists() else {}
    out = []
    for i, r in enumerate(rows):
        doi = "10.1038/" + r["doi_suffix"]
        if doi not in cache:
            j = get("https://api.crossref.org/works/" + doi)
            cache[doi] = j["message"] if j else None
            time.sleep(0.15)
            if i % 50 == 0:
                json.dump(cache, open(cache_p, "w"))
        m = cache[doi] or {}
        au = m.get("author", [])
        names = ["{} {}".format(a.get("given", ""), a.get("family", "")).strip() for a in au]
        kind = "reply" if is_reply(r["title"]) else "comment"
        date = dparts(m) if m else None
        orig, lag = "", ""
        if kind == "comment" and m:
            pre = JPREFIX[r["journal"]]
            for ref in m.get("reference", []):
                rd = (ref.get("DOI") or "").lower()
                if rd.startswith("10.1038/" + pre) and rd != doi.lower():
                    orig = rd
                    break
            if orig:
                if orig not in cache:
                    j = get("https://api.crossref.org/works/" + orig)
                    cache[orig] = j["message"] if j else None
                    time.sleep(0.15)
                od = dparts(cache[orig]) if cache.get(orig) else None
                if od and date:
                    lag = (date - od).days
        out.append({**r, "doi": doi, "kind": kind, "crossref_type": m.get("type", ""),
                    "crossref_subtype": m.get("subtype", ""), "n_authors": len(au),
                    "first_author": names[0] if names else "", "authors": "; ".join(names),
                    "affil_first": "; ".join(x.get("name", "") for x in (au[0].get("affiliation", []) if au else [])),
                    "crossref_date": date.isoformat() if date else "", "original_doi": orig, "lag_days": lag})
    json.dump(cache, open(cache_p, "w"))
    with open(D / "ma_enriched.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)

    # A1: registered types
    t = Counter((o["kind"], o["crossref_type"]) for o in out)
    with open(D / "summary_types.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["kind", "crossref_type", "n"])
        for (k, ty), n in sorted(t.items()):
            w.writerow([k, ty, n])
    # A2: comments per journal/year, single-author share, median lag, authors with >=2 comments in family
    by = defaultdict(list)
    for o in out:
        if o["kind"] == "comment":
            by[(o["journal"], o["year"])].append(o)
    years = sorted({o["year"] for o in out})
    with open(D / "summary_comments_by_year.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["journal", "year", "comments", "replies", "single_author_comments", "median_lag_days"])
        for j in JPREFIX:
            for y in years:
                cs = by.get((j, y), [])
                rs = [o for o in out if o["journal"] == j and o["year"] == y and o["kind"] == "reply"]
                lags = sorted(int(c["lag_days"]) for c in cs if str(c["lag_days"]).lstrip("-").isdigit())
                med = lags[len(lags) // 2] if lags else ""
                w.writerow([j, y, len(cs), len(rs), sum(1 for c in cs if c["n_authors"] == 1), med])
    fa = Counter(o["first_author"] for o in out if o["kind"] == "comment" and o["first_author"])
    with open(D / "summary_repeat_first_authors.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["first_author", "n_comments_2016_2026"])
        for a, n in fa.most_common():
            if n >= 2:
                w.writerow([a, n])
    print(f"items {len(out)}; comments {sum(o['kind']=='comment' for o in out)}; types {dict(t)}", file=sys.stderr)


if __name__ == "__main__":
    main()
