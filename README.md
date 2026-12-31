# Banana Leaf Disease Systematic Review — Study Index (`2020–2026`)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Structured literature metadata index supporting the PRISMA 2020 systematic review:

> **Deep Learning–Based Banana Leaf Disease Detection, Explainable Diagnosis and Agronomic Recommendation Systems: A Systematic Review (2020–2026)**
> Author: **Jayesh K. Uttale**, Department of Computer Science, PP Savani University, Surat, Gujarat, India (`jayeshuttale@gmail.com`)

## Repository Contents

| File | Description |
| :--- | :--- |
| `papers_index.csv` | Bibliographic and verification index of the 55 candidate open-access papers screened for the review (covering `p1`–`p55`, including DOIs, venues, years, citations, page counts, download URLs, and direct Google Scholar search links). |
| `LICENSE` | Creative Commons Attribution 4.0 International (**CC BY 4.0**) license. |

## Search & Deduplication Summary

- **Sources queried:** OpenAlex API and arXiv OAI repositories (23 Boolean queries, last search date: **23 December 2026**), cross-checked against Google Scholar metadata.
- **Screening flow:** 130 open-access records identified → 92 valid multi-page PDFs retrieved and screened → 55 top-ranked core studies audited → **1 duplicate preprint removed** (`Sanga et al., 2020`, `arXiv:2004.03718`, duplicate of peer-reviewed `ETASR` article `10.48084/etasr.3452`) → **54 unique included studies** in the final systematic review (plus 1 background systematic review cited for context: `Prasetyo & Utami, 2024`, `10.35671/telematika.v17i2.2809`).
- **Note:** Full-text PDFs are **not** redistributed in this repository; each row links directly to the original open-access source and DOI / Google Scholar lookup URL.

## Columns in `papers_index.csv`

- `ID` — Local study identifier (`p1`–`p55`)
- `Filename` — Reference PDF filename (`p1.pdf`–`p55.pdf`)
- `Title` — Full paper title
- `Authors` — Author list (semicolon-separated)
- `Year` / `Publish Date` — Publication year and date
- `Venue` — Journal, conference proceeding, or repository
- `Citations` — OpenAlex citation count at retrieval date
- `Pages` / `Size (KB)` — Verified PDF page count and file size
- `DOI` — Digital Object Identifier (where registered)
- `Downloaded From` — Open-access PDF source URL
- `Google Scholar Link` — Direct Google Scholar lookup URL

## How to Cite

```bibtex
@dataset{uttale2026_banana_slr_index,
  author       = {Uttale, Jayesh K.},
  title        = {Banana Leaf Disease Systematic Review (2020--2026): Study Index Dataset},
  year         = {2026},
  publisher    = {GitHub},
  license      = {CC-BY-4.0}
}
```

## License

This dataset and metadata index are released under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** license. See [LICENSE](LICENSE) for details.
