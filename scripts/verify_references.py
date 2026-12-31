import concurrent.futures
import json
import re
import time
from pathlib import Path
import requests

SCRATCH = Path(r"C:\Users\Dhanlaxmi\.gemini\antigravity\brain\0de4df96-579b-4432-ab6b-c5b2a17ca2d3\scratch")
ANALYZED = json.loads((SCRATCH / "analyzed_papers.json").read_text(encoding="utf-8"))
OUT_VER = SCRATCH / "ref_verification_report.json"

HEADERS = {
    "User-Agent": "SystematicReviewVerifier/1.0 (mailto:jayeshuttale@gmail.com)",
    "Accept": "application/json",
}


def clean_doi(doi: str) -> str:
    if not doi:
        return ""
    d = doi.strip()
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d, flags=re.I)
    return d.strip()


def check_one(p: dict) -> dict:
    raw_doi = p.get("doi") or ""
    doi = clean_doi(raw_doi)
    pid = p["id"]
    idx = p["index"]
    title = p["title"]
    authors = p.get("authors") or []
    venue = p.get("venue") or ""
    year = p.get("year") or 0

    status = "NO_DOI"
    http_code = None
    resolved_url = ""
    crossref_title = ""
    crossref_journal = ""
    publisher_type = "Journal/Conference"
    vl = venue.lower()
    if any(k in vl for k in ["arxiv", "ssrn", "research square", "zenodo", "preprint"]):
        publisher_type = "Preprint/Repository"
    elif "ieee" in vl or "conference" in vl or "ecice" in vl or "int. conf" in vl:
        publisher_type = "Conference Proceeding"

    if doi:
        # Check Crossref first for metadata verification (fast & authoritative)
        if not doi.lower().startswith(("10.48550/arxiv", "10.5281/zenodo")):
            try:
                cr = requests.get(f"https://api.crossref.org/works/{doi}", headers=HEADERS, timeout=12)
                if cr.status_code == 200:
                    msg = cr.json().get("message", {})
                    tlist = msg.get("title") or []
                    crossref_title = tlist[0] if tlist else ""
                    clist = msg.get("container-title") or []
                    crossref_journal = clist[0] if clist else ""
                    status = "VERIFIED_CROSSREF"
                    http_code = 200
                    resolved_url = msg.get("URL") or f"https://doi.org/{doi}"
            except Exception:
                pass

        # Fallback: direct HEAD/GET to doi.org
        if status != "VERIFIED_CROSSREF":
            try:
                r = requests.head(
                    f"https://doi.org/{doi}",
                    headers={"User-Agent": "Mozilla/5.0"},
                    allow_redirects=True,
                    timeout=12,
                )
                http_code = r.status_code
                resolved_url = r.url
                if 200 <= r.status_code < 400:
                    status = "VERIFIED_RESOLVES"
                elif r.status_code in (403, 405, 418):
                    # Often publisher bot-wall on valid DOI
                    status = "RESOLVES_PROTECTED"
                else:
                    status = f"HTTP_{r.status_code}"
            except Exception as e:
                status = f"ERROR:{type(e).__name__}"

    return {
        "index": idx,
        "id": pid,
        "title": title,
        "authors": authors,
        "year": year,
        "venue": venue,
        "publisher_type": publisher_type,
        "doi": doi,
        "doi_url": f"https://doi.org/{doi}" if doi else "",
        "status": status,
        "http_code": http_code,
        "resolved_url": resolved_url,
        "crossref_title": crossref_title,
        "crossref_journal": crossref_journal,
        "non_ascii_authors": any(ord(ch) > 127 for a in authors for ch in a),
    }


def main():
    print(f"Verifying {len(ANALYZED)} references...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(check_one, ANALYZED))
    results.sort(key=lambda x: x["index"])

    OUT_VER.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    from collections import Counter
    print("DOI Verification Summary:", dict(Counter(r["status"] for r in results)))
    print("Publisher Type Summary:", dict(Counter(r["publisher_type"] for r in results)))
    missing = [r for r in results if not r["doi"]]
    print(f"Missing DOIs ({len(missing)}):", [(r["id"], r["title"][:60]) for r in missing])
    non_ascii = [r for r in results if r["non_ascii_authors"]]
    print(f"Non-ASCII author names ({len(non_ascii)}):", [(r["id"], r["authors"]) for r in non_ascii])
    issues = [r for r in results if r["status"].startswith(("HTTP_", "ERROR:"))]
    print(f"Resolution issues ({len(issues)}):", [(r["id"], r["doi"], r["status"]) for r in issues])


if __name__ == "__main__":
    main()
