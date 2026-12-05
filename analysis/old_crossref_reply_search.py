"""Supporting analyses A1/A2: Matters Arising in Nature-family journals, from public Crossref metadata.

Identification. Since about 2019 Nature-family journals publish a Matters Arising (MA) together with the original
authors' reply, and the reply is titled "Reply to: <title of the Matters Arising>". Each "Reply to:" item therefore
marks one published MA exchange; the MA itself is found as the item in the same journal whose title equals the
text after "Reply to: ". An MA published without a reply is missed, so counts are lower bounds.

Outputs (../data/):
  replies.csv        one row per reply: journal, year, DOI, title, Crossref type, n authors, first author
  ma_pairs.csv       reply matched to its MA: MA DOI, MA Crossref type, MA authors, days between
  summary_by_year.csv  replies per journal and year

Only public metadata is requested; no personal data beyond published author names is stored.
"""
import csv, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
UA = "LetterMillCosts/0.1 (research script; https://github.com/akmaier/LetterMillCosts)"
JOURNALS = {
    "Nature": "0028-0836",
    "Nature Communications": "2041-1723",
    "Nature Medicine": "1078-8956",
    "Nature Machine Intelligence": "2522-5839",
    "npj Digital Medicine": "2398-6352",
    "Nature Human Behaviour": "2397-3374",
    "Nature Methods": "1548-7091",
    "Nature Biomedical Engineering": "2157-846X",
    "Scientific Reports": "2045-2322",
}
FROM, UNTIL = "2016-01-01", "2026-12-31"


def get(url, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001 - network retry
            time.sleep(2 * (i + 1))
            err = e
    raise RuntimeError(f"{url}: {err}")


def year(m):
    for k in ("published-print", "published-online", "issued", "published"):
        dp = (m.get(k) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]:
            return dp[0]
    return [None]


def date_ord(dp):
    import datetime
    try:
        return datetime.date(dp[0], (dp + [1, 1])[1] or 1, (dp + [1, 1, 1])[2] or 1).toordinal()
    except Exception:  # noqa: BLE001
        return None


def authors(m):
    return ["{} {}".format(a.get("given", ""), a.get("family", "")).strip() for a in m.get("author", [])]


def iter_query(issn, title_q):
    cursor = "*"
    sel = "DOI,title,author,type,published-print,published-online,issued,published"
    while True:
        q = urllib.parse.urlencode({
            "filter": f"issn:{issn},from-pub-date:{FROM},until-pub-date:{UNTIL}",
            "query.title": title_q, "select": sel, "rows": 1000, "cursor": cursor})
        d = get("https://api.crossref.org/works?" + q)["message"]
        items = d.get("items", [])
        yield from items
        if not items or len(items) < 1000:
            return
        cursor = d["next-cursor"]


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def main():
    replies = []
    for jn, issn in JOURNALS.items():
        n = 0
        for m in iter_query(issn, "reply to"):
            t = (m.get("title") or [""])[0].strip()
            if not re.match(r"^reply to\s*:", t, re.I):
                continue
            dp = year(m)
            au = authors(m)
            replies.append({"journal": jn, "year": dp[0], "date": "-".join(map(str, dp)), "doi": m["DOI"],
                            "title": t, "crossref_type": m.get("type"), "n_authors": len(au),
                            "first_author": au[0] if au else ""})
            n += 1
        print(f"{jn}: {n} replies", file=sys.stderr)
    with open(OUT / "replies.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(replies[0]))
        w.writeheader(); w.writerows(replies)

    # summary
    from collections import Counter
    c = Counter((r["journal"], r["year"]) for r in replies)
    years = sorted({y for _, y in c if y})
    with open(OUT / "summary_by_year.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["journal"] + years)
        for jn in JOURNALS:
            w.writerow([jn] + [c.get((jn, y), 0) for y in years])

    # match each reply to its MA (same journal, title = text after "Reply to:")
    pairs = []
    for r in replies:
        ma_title = re.sub(r"^reply to\s*:\s*", "", r["title"], flags=re.I)
        issn = JOURNALS[r["journal"]]
        q = urllib.parse.urlencode({"filter": f"issn:{issn},from-pub-date:{FROM}", "query.title": ma_title,
                                    "select": "DOI,title,author,type,published-print,published-online,issued,published",
                                    "rows": 10})
        try:
            items = get("https://api.crossref.org/works?" + q)["message"]["items"]
        except RuntimeError:
            items = []
        hit = next((m for m in items if norm((m.get("title") or [""])[0]) == norm(ma_title)
                    and m["DOI"].lower() != r["doi"].lower()), None)
        row = dict(r)
        if hit:
            au = authors(hit)
            dp = year(hit)
            row.update({"ma_doi": hit["DOI"], "ma_crossref_type": hit.get("type"), "ma_n_authors": len(au),
                        "ma_first_author": au[0] if au else "", "ma_authors": "; ".join(au),
                        "ma_date": "-".join(map(str, dp))})
        else:
            row.update({"ma_doi": "", "ma_crossref_type": "", "ma_n_authors": "", "ma_first_author": "",
                        "ma_authors": "", "ma_date": ""})
        pairs.append(row)
        time.sleep(0.2)
    with open(OUT / "ma_pairs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0]))
        w.writeheader(); w.writerows(pairs)
    print(f"pairs: {len(pairs)}, matched: {sum(1 for p in pairs if p['ma_doi'])}", file=sys.stderr)


if __name__ == "__main__":
    main()
