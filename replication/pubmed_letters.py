"""Download all PubMed records with publication type Letter, 2005-01 .. 2026-12, with author ORCIDs.

Independent re-creation (and extension to 2026) of the dataset of Cancellario et al., "Robot pen pals",
Research Integrity and Peer Review 2026, who used PubMed Letter records 2005-01-01 .. 2025-09-13.

Per month: esearch  letter[pt] AND (YYYY/MM/01:YYYY/MM/31[dp])  with history, then efetch XML in batches of 500.
Output: data/letters_<year>.jsonl.gz  (gitignored: contains author names)
Fields: pmid, year, month, journal, nlm_id, pub_types, title, authors[{last, fore, initials, orcid, affil}]
NCBI E-utilities without API key: <= 3 requests/s.
"""
import calendar, gzip, json, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(__file__).resolve().parent / "data"
OUT.mkdir(exist_ok=True)
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = "LetterMillCosts"


def call(endpoint, params, tries=8):
    params = dict(params, tool=TOOL)
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        try:
            time.sleep(0.36)
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"{endpoint}: {err}")


def parse(xml):
    out = []
    root = ET.fromstring(xml)
    for art in root.findall(".//PubmedArticle"):
        mc = art.find("MedlineCitation")
        a = mc.find("Article")
        pmid = mc.findtext("PMID")
        j = a.find("Journal")
        jd = j.find("JournalIssue/PubDate") if j is not None else None
        year = (jd.findtext("Year") if jd is not None else None) or (jd.findtext("MedlineDate") or "")[:4] if jd is not None else None
        month = jd.findtext("Month") if jd is not None else None
        authors = []
        for au in a.findall("AuthorList/Author"):
            orcid = ""
            for ident in au.findall("Identifier"):
                if ident.get("Source") == "ORCID":
                    orcid = (ident.text or "").strip().replace("https://orcid.org/", "").replace("http://orcid.org/", "")
            aff = au.findtext("AffiliationInfo/Affiliation") or ""
            authors.append({"last": au.findtext("LastName") or au.findtext("CollectiveName") or "",
                            "fore": au.findtext("ForeName") or "", "initials": au.findtext("Initials") or "",
                            "orcid": orcid, "affil": aff[:300]})
        out.append({"pmid": pmid, "year": year, "month": month,
                    "journal": (j.findtext("Title") if j is not None else "") or "",
                    "nlm_id": mc.findtext("MedlineJournalInfo/NlmUniqueID") or "",
                    "pub_types": [p.text for p in a.findall("PublicationTypeList/PublicationType")],
                    "title": "".join(a.find("ArticleTitle").itertext()) if a.find("ArticleTitle") is not None else "",
                    "authors": authors})
    return out


def month_records(y, m):
    last = calendar.monthrange(y, m)[1]
    term = f'letter[pt] AND ("{y}/{m:02d}/01"[dp] : "{y}/{m:02d}/{last}"[dp])'
    r = json.loads(call("esearch.fcgi", {"db": "pubmed", "term": term, "usehistory": "y", "retmode": "json",
                                         "retmax": 0}))["esearchresult"]
    n, we, qk = int(r["count"]), r["webenv"], r["querykey"]
    recs = []
    for start in range(0, n, 500):
        xml = call("efetch.fcgi", {"db": "pubmed", "query_key": qk, "WebEnv": we, "retstart": start,
                                   "retmax": 500, "retmode": "xml"})
        recs.extend(parse(xml))
    return n, recs


def main():
    years = range(int(sys.argv[1]) if len(sys.argv) > 1 else 2005, (int(sys.argv[2]) if len(sys.argv) > 2 else 2026) + 1)
    for y in years:
        f = OUT / f"letters_{y}.jsonl.gz"
        if f.exists():
            continue
        tmp = OUT / f"letters_{y}.jsonl.gz.part"
        total, got = 0, 0
        with gzip.open(tmp, "wt") as fh:
            for m in range(1, 13):
                n, recs = month_records(y, m)
                total += n
                got += len(recs)
                for rec in recs:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        tmp.rename(f)
        print(f"{y}: esearch {total}, fetched {got}", flush=True)


if __name__ == "__main__":
    main()
