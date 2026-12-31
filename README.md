# Banana Leaf Disease Systematic Review — Data & Verification Archive (2020–2026)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Structured literature metadata, DOI verification report, search log summary, and reproducible Python scripts supporting the PRISMA 2020 systematic review:

> **Deep Learning–Based Banana Leaf Disease Detection, Explainable Diagnosis and Agronomic Recommendation Systems: A Systematic Review (2020–2026)**
> Author: **Jayesh K. Uttale**, School of Engineering, PP Savani University, Surat, Gujarat, India (\jayeshuttale@gmail.com\)

## Repository Contents

| File | Description |
| :--- | :--- |
| \papers_index.csv\ | Bibliographic and verification index of the 55 candidate open-access papers screened (\p1\–\p55\), including DOIs, venues, years, citations, page counts, source URLs, and direct Google Scholar lookup links. |
| \
ef_verification_report.json\ | Live Crossref API and \doi.org\ verification audit report for all references. |
| \search_log_summary.json\ | PRISMA 2020 search date (23 December 2026), sources, screening counts, duplicate removal note, and DOI verification totals. |
| \scripts/search_papers.py\ | OpenAlex and arXiv API search & relevance ranking script. |
| \scripts/analyze_pdfs.py\ | PyMuPDF automated extraction script for models, diseases, datasets, metrics, XAI, severity, and recommendation flags. |
| \scripts/verify_references.py\ | Live Crossref REST API and \doi.org\ DOI checker script. |
| \LICENSE\ | Creative Commons Attribution 4.0 International (**CC BY 4.0**) license. |

## Search & Deduplication Summary

- **Sources queried:** OpenAlex API and arXiv OAI repositories (23 Boolean queries, last search date: **23 December 2026**), cross-checked against Google Scholar metadata.
- **PRISMA flow:** 130 open-access records identified → 38 unretrievable → 92 valid multi-page PDFs screened → 37 excluded → 55 core studies audited → **1 duplicate preprint removed** (\Sanga et al., 2020\, \rXiv:2004.03718\, duplicate of peer-reviewed \ETASR\ article \10.48084/etasr.3452\) → **54 unique included studies** (+ 1 background review: \Prasetyo & Utami, 2024\, \10.35671/telematika.v17i2.2809\).
- **Note:** Full-text third-party PDFs are **not** redistributed here; each row links directly to the original open-access source and DOI / Google Scholar URL.

## How to Cite

\\\ibtex
@dataset{uttale2026_banana_slr_index,
  author       = {Uttale, Jayesh K.},
  title        = {Banana Leaf Disease Systematic Review (2020--2026): Study Index, Verification Audit, and Scripts},
  year         = {2026},
  publisher    = {GitHub},
  url          = {https://github.com/jayeshuttale/banana-leaf-disease-slr-index},
  license      = {CC-BY-4.0}
}
\\\

## License

Released under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. See [LICENSE](LICENSE).
