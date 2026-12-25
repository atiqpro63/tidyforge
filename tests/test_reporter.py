from pathlib import Path

from tidyforge.auditor import audit_table
from tidyforge.loader import load_table
from tidyforge.reporter import build_audit_report

SAMPLE=Path(__file__).resolve().parent.parent / "samples" / "messy_sales.csv"


def test_report_contains_score_and_schema_digest():
    df, meta=load_table(SAMPLE)
    audit=audit_table(df, meta)
    md=build_audit_report(meta, audit, rows_after=4)
    assert f"{audit['score']}/100" in md
    assert "LLM-Ready Schema Digest" in md
    assert "order_id (id_string)" in md
