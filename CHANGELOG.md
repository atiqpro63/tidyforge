# Changelog

## v0.1.0 - 2026-12-25
- Smart loader with encoding, UTF-8 BOM, delimiter, and `.xlsx` support
- Data Health Auditor (0–100 score, leading-zero IDs, hidden nulls, constant columns, formula-injection checks)
- Safe DataFrame cleaner and reproducible Pandas script generator (`cleaning_pipeline.py`)
- Markdown audit report (`AUDIT_REPORT.md`) with compact LLM-ready schema digest
- CLI (`inspect`, `clean`, `--out`, `--dry-run`) and Streamlit web UI with built-in demo sample
- GitHub Actions CI (`ruff` + `pytest`), issue templates, and contributing docs
