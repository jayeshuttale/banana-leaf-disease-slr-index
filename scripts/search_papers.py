import json
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
import requests

OUT_DIR = Path(r"C:\Users\Dhanlaxmi\.gemini\antigravity\brain\0de4df96-579b-4432-ab6b-c5b2a17ca2d3\scratch")
OUT_DIR.mkdir(parents=True, exist_ok=True)
CANDIDATES_FILE = OUT_DIR / "candidates.json"

HEADERS = {
    "User-Agent": "AcademicLiteratureSurvey/1.0 (mailto:research-survey@example.org)",
    "Accept": "application/json",
}

OPENALEX_QUERIES = [
    ("banana leaf disease recommendation system", 50),
    ("banana leaf disease advisory treatment recommendation mobile", 40),
    ("banana leaf disease detection deep learning", 50),
    ("banana leaf disease classification CNN transfer learning", 50),
    ("banana leaf disease YOLO object detection", 45),
    ("banana leaf disease vision transformer attention hybrid", 40),
    ("banana leaf disease segmentation severity Grad-CAM explainable", 40),
    ("banana leaf disease mobile app IoT edge farmer", 40),
    ("banana leaf disease review survey deep learning", 35),
    ("banana sigatoka leaf disease detection deep learning", 40),
    ("banana fusarium panama disease leaf detection", 35),
    ("banana cordana pestalotiopsis bunchy top leaf disease", 35),
    ("musa leaf disease classification convolutional neural network", 35),
]

ARXIV_QUERIES = [
    'all:"banana leaf" AND all:disease',
    'all:banana AND all:"leaf disease" AND all:detection',
    'all:banana AND all:disease AND all:recommendation',
    'all:banana AND all:sigatoka AND (all:detection OR all:classification)',
]

S2_QUERIES = [
    "banana leaf disease detection recommendation system",
    "banana leaf disease classification deep learning CNN",
    "banana leaf disease YOLO vision transformer",
]


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def reconstruct_abstract(inv_index) -> str:
    if not inv_index or not isinstance(inv_index, dict):
        return ""
    pos_map = {}
    for word, positions in inv_index.items():
        if isinstance(positions, list):
            for p in positions:
                pos_map[p] = word
    if not pos_map:
        return ""
    return " ".join(pos_map[i] for i in sorted(pos_map.keys()))


def relevance_score(title: str, abstract: str, year: int, citations: int) -> tuple[int, bool]:
    t = (title or "").lower()
    a = (abstract or "").lower()
    full = f"{t} {a}"

    has_banana = any(k in full for k in ["banana", "musa ", "musa spp", "plantain"])
    has_leaf_or_disease = any(
        k in full
        for k in [
            "leaf disease", "diseases", "disease", "sigatoka", "cordana",
            "pestalotiopsis", "fusarium", "panama", "bunchy top", "xanthomonas",
            "bacterial wilt", "anthracnose", "mosaic", "foliar", "blight",
        ]
    )
    is_relevant = has_banana and has_leaf_or_disease
    if not is_relevant:
        return -100, False

    score = 0
    if "banana" in t:
        score += 30
    if "leaf" in t:
        score += 20
    if "disease" in t:
        score += 20
    if any(k in t for k in ["recommendation", "advisory", "treatment", "remedy", "decision support", "expert system", "management system"]):
        score += 35
    elif any(k in a for k in ["recommendation", "advisory", "treatment", "remedy", "pesticide", "fungicide", "farmer"]):
        score += 15

    if any(k in t for k in ["detection", "classification", "diagnosis", "recognition", "identification", "segmentation"]):
        score += 18
    if any(k in t for k in ["deep learning", "cnn", "convolutional", "yolo", "transformer", "vit", "efficientnet", "resnet", "mobilenet", "vgg", "machine learning"]):
        score += 12
    if any(k in t for k in ["review", "survey", "systematic"]):
        score += 10
    if any(k in t for k in ["mobile", "android", "flutter", "app", "web", "iot", "real-time", "edge"]):
        score += 10
    if any(k in t for k in ["explainable", "grad-cam", "xai", "severity", "attention"]):
        score += 8

    # Recency boost
    if year and year >= 2023:
        score += 12
    elif year and year >= 2020:
        score += 8
    elif year and year >= 2017:
        score += 3

    # Mild citation boost (capped so newer exact matches still rank high)
    score += min((citations or 0) // 10, 10)
    # Exclude fruit/ripeness-only papers if no leaf/disease in title
    if ("fruit" in t or "ripeness" in t or "shelf life" in t) and "leaf" not in t and "disease" not in t:
        score -= 40
    # Exclude pure agronomy/genetics unless detection/ML/recommendation present
    if not any(k in full for k in ["deep learning", "machine learning", "neural network", "cnn", "yolo", "image", "computer vision", "recommendation", "detection", "classification", "diagnosis"]):
        score -= 50

    return score, score >= 20


def search_openalex(seen: dict):
    session = requests.Session()
    session.headers.update(HEADERS)
    for query, per_page in OPENALEX_QUERIES:
        url = "https://api.openalex.org/works"
        params = {
            "search": query,
            "filter": "is_oa:true,type:article|preprint|conference-paper|book-chapter",
            "per-page": per_page,
            "sort": "relevance_score:desc",
        }
        try:
            r = session.get(url, params=params, timeout=25)
            r.raise_for_status()
            data = r.json()
            results = data.get("results", [])
            added = 0
            for w in results:
                title = (w.get("title") or "").strip()
                if not title:
                    continue
                nt = norm_title(title)
                doi = (w.get("doi") or "").strip()
                year = w.get("publication_year") or 0
                pub_date = w.get("publication_date") or (str(year) if year else "")
                citations = w.get("cited_by_count") or 0
                abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
                score, ok = relevance_score(title, abstract, year, citations)
                if not ok:
                    continue

                pdf_urls = []
                best_oa = w.get("best_oa_location") or {}
                if best_oa.get("pdf_url"):
                    pdf_urls.append(best_oa["pdf_url"])
                for loc in w.get("locations") or []:
                    pu = loc.get("pdf_url")
                    if pu and pu not in pdf_urls:
                        pdf_urls.append(pu)
                oa_url = (w.get("open_access") or {}).get("oa_url") or ""
                if oa_url and oa_url.lower().endswith(".pdf") and oa_url not in pdf_urls:
                    pdf_urls.append(oa_url)
                if not pdf_urls and not oa_url:
                    continue

                authors = []
                for auth in w.get("authorships") or []:
                    name = (auth.get("author") or {}).get("display_name")
                    if name:
                        authors.append(name)

                venue = ""
                primary_loc = w.get("primary_location") or {}
                src = primary_loc.get("source") or {}
                venue = src.get("display_name") or ""

                landing_url = best_oa.get("landing_page_url") or primary_loc.get("landing_page_url") or oa_url or doi
                if nt in seen:
                    # Merge pdf_urls
                    for u in pdf_urls:
                        if u not in seen[nt]["pdf_urls"]:
                            seen[nt]["pdf_urls"].append(u)
                    if not seen[nt]["abstract"] and abstract:
                        seen[nt]["abstract"] = abstract
                    continue

                seen[nt] = {
                    "source": "OpenAlex",
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "pub_date": pub_date,
                    "venue": venue,
                    "doi": doi,
                    "citations": citations,
                    "abstract": abstract[:3000],
                    "pdf_urls": pdf_urls,
                    "landing_url": landing_url,
                    "oa_url": oa_url,
                    "scholar_search_url": f"https://scholar.google.com/scholar?q={urllib.parse.quote_plus(title)}",
                    "score": score,
                }
                added += 1
            print(f"[OpenAlex] '{query}' -> {len(results)} raw, +{added} new (total {len(seen)})", flush=True)
            time.sleep(0.4)
        except Exception as e:
            print(f"[OpenAlex] Error on '{query}': {e}", flush=True)


def search_arxiv(seen: dict):
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for query in ARXIV_QUERIES:
        url = "https://export.arxiv.org/api/query"
        params = {"search_query": query, "start": 0, "max_results": 35}
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=25)
            r.raise_for_status()
            root = ET.fromstring(r.content)
            entries = root.findall("atom:entry", ns)
            added = 0
            for e in entries:
                title = re.sub(r"\s+", " ", (e.findtext("atom:title", "", ns) or "")).strip()
                if not title:
                    continue
                nt = norm_title(title)
                abstract = re.sub(r"\s+", " ", (e.findtext("atom:summary", "", ns) or "")).strip()
                pub = (e.findtext("atom:published", "", ns) or "")[:10]
                year = int(pub[:4]) if pub[:4].isdigit() else 0
                score, ok = relevance_score(title, abstract, year, 0)
                if not ok:
                    continue
                authors = [a.findtext("atom:name", "", ns).strip() for a in e.findall("atom:author", ns) if a.findtext("atom:name", "", ns)]
                aid = e.findtext("atom:id", "", ns).strip()
                pdf_url = ""
                for link in e.findall("atom:link", ns):
                    if link.attrib.get("title") == "pdf" or link.attrib.get("type") == "application/pdf":
                        pdf_url = link.attrib.get("href", "")
                if not pdf_url and "abs/" in aid:
                    pdf_url = aid.replace("abs/", "pdf/") + ".pdf"
                if not pdf_url:
                    continue
                if nt in seen:
                    if pdf_url not in seen[nt]["pdf_urls"]:
                        seen[nt]["pdf_urls"].insert(0, pdf_url)
                    continue
                seen[nt] = {
                    "source": "arXiv",
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "pub_date": pub,
                    "venue": "arXiv Preprint",
                    "doi": "",
                    "citations": 0,
                    "abstract": abstract[:3000],
                    "pdf_urls": [pdf_url],
                    "landing_url": aid,
                    "oa_url": pdf_url,
                    "scholar_search_url": f"https://scholar.google.com/scholar?q={urllib.parse.quote_plus(title)}",
                    "score": score,
                }
                added += 1
            print(f"[arXiv] '{query}' -> {len(entries)} raw, +{added} new (total {len(seen)})", flush=True)
            time.sleep(0.6)
        except Exception as e:
            print(f"[arXiv] Error on '{query}': {e}", flush=True)


def search_semanticscholar(seen: dict):
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    fields = "title,authors,year,publicationDate,venue,externalIds,citationCount,abstract,openAccessPdf,url"
    for query in S2_QUERIES:
        params = {"query": query, "limit": 50, "fields": fields, "openAccessPdf": ""}
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=25)
            if r.status_code == 429:
                print(f"[S2] Rate limited on '{query}', skipping", flush=True)
                continue
            r.raise_for_status()
            data = r.json()
            rows = data.get("data") or []
            added = 0
            for p in rows:
                title = (p.get("title") or "").strip()
                if not title:
                    continue
                nt = norm_title(title)
                abstract = (p.get("abstract") or "").strip()
                year = p.get("year") or 0
                citations = p.get("citationCount") or 0
                score, ok = relevance_score(title, abstract, year, citations)
                if not ok:
                    continue
                oap = p.get("openAccessPdf") or {}
                pdf_url = oap.get("url") or ""
                if not pdf_url:
                    continue
                ext = p.get("externalIds") or {}
                doi = f"https://doi.org/{ext['DOI']}" if ext.get("DOI") else ""
                authors = [a.get("name") for a in (p.get("authors") or []) if a.get("name")]
                if nt in seen:
                    if pdf_url not in seen[nt]["pdf_urls"]:
                        seen[nt]["pdf_urls"].append(pdf_url)
                    if not seen[nt]["abstract"] and abstract:
                        seen[nt]["abstract"] = abstract[:3000]
                    continue
                seen[nt] = {
                    "source": "SemanticScholar",
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "pub_date": p.get("publicationDate") or str(year or ""),
                    "venue": p.get("venue") or "",
                    "doi": doi,
                    "citations": citations,
                    "abstract": abstract[:3000],
                    "pdf_urls": [pdf_url],
                    "landing_url": p.get("url") or doi or pdf_url,
                    "oa_url": pdf_url,
                    "scholar_search_url": f"https://scholar.google.com/scholar?q={urllib.parse.quote_plus(title)}",
                    "score": score,
                }
                added += 1
            print(f"[S2] '{query}' -> {len(rows)} raw, +{added} new (total {len(seen)})", flush=True)
            time.sleep(1.0)
        except Exception as e:
            print(f"[S2] Error on '{query}': {e}", flush=True)


def main():
    seen = {}
    search_openalex(seen)
    search_arxiv(seen)
    search_semanticscholar(seen)

    ranked = sorted(seen.values(), key=lambda x: (x["score"], x["year"], x["citations"]), reverse=True)
    # Keep candidates that have at least one direct PDF URL first
    with_pdf = [c for c in ranked if c.get("pdf_urls")]
    CANDIDATES_FILE.write_text(json.dumps(with_pdf, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {len(with_pdf)} open-access candidates with PDF links to {CANDIDATES_FILE}")
    print("\nTop 20 candidates:")
    for i, c in enumerate(with_pdf[:20], 1):
        print(f"  {i:2d}. [score={c['score']:3d}] ({c['year']}) {c['title'][:90]} | {len(c['pdf_urls'])} pdf(s)")


if __name__ == "__main__":
    main()
