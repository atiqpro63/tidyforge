# tidyforge

Offline CSV/Excel auditor, safe cleaner, and reproducible Pandas pipeline generator.

![CI](https://github.com/atiqpro63/tidyforge/actions/workflows/ci.yml/badge.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B.svg)](https://tidyforge.streamlit.app)

## Live Demo

Try it in the browser with no install: **[Launch tidyforge on Streamlit Community Cloud](https://YOUR-APP.streamlit.app)**

![tidyforge landing page](docs/ui-home.png)

![tidyforge sample audit dashboard](docs/ui-results.png)

Drop in a broken CSV or Excel file and get **3 artifacts in seconds** — without sending private data to any server:

1. `clean_<file>.csv` — trimmed, deduplicated, formula-safe copy (leading zeros preserved)
2. `cleaning_pipeline.py` — standalone, commented **Pandas** script reproducing every fix
3. `AUDIT_REPORT.md` — 0–100 Data Health Score, issue summary table, and compact **LLM-Ready Schema Digest**

## Quick Start

```bash
git clone [https://github.com/atiqpro63/tidyforge.git](https://github.com/atiqpro63/tidyforge.git)
cd tidyforge
pip install -e ".[ui]"

tidyforge inspect samples/messy_sales.csv
tidyforge clean samples/messy_sales.csv --out tidy_out
streamlit run app.py
```

Add `--dry-run` to `tidyforge clean` to preview the summary without writing files.

## What It Catches

| Problem | tidyforge Action |
| :--- | :--- |
| Wrong encoding / UTF-8 BOM | Auto-detects `utf-8-sig` with encoding fallback |
| `;`, `\t`, `\|` delimiters | Sniffs delimiter automatically with header fallback |
| Hidden nulls (`N/A`, `--`, `NULL`, `nil`, etc.) | Normalizes cleanly to empty strings |
| Leading-zero IDs (`00412`, phone/ZIP/roll numbers) | Keeps columns as text strings |
| Excel formula injection (`=`, `+`, `@`, unsafe `-`) | Prefixes unsafe cells with `'`, ignores negative numbers |
| Messy headers & duplicate rows | Converts to `snake_case`, trims whitespace, drops duplicates |
| Constant columns | Flags single-value columns for review |

## Contributing

Issues and Pull Requests are welcome! Check [CONTRIBUTING.md](CONTRIBUTING.md) and browse open `good first issue` tickets.

## License

MIT
