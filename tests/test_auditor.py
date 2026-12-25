from pathlib import Path

from tidyforge.auditor import audit_table, is_formula_risk, normalize_headers
from tidyforge.loader import load_table, load_table_bytes

SAMPLE=Path(__file__).resolve().parent.parent / "samples" / "messy_sales.csv"


def test_formula_risk_ignores_negative_numbers():
    assert is_formula_risk("=1+1") is True
    assert is_formula_risk("@SUM(A1)") is True
    assert is_formula_risk("-cmd|test") is True
    assert is_formula_risk("-45.20") is False
    assert is_formula_risk("--") is False


def test_audit_detects_all_sample_issues():
    df, meta=load_table(SAMPLE)
    audit=audit_table(df, meta)
    assert audit["duplicate_rows"]==1
    assert audit["hidden_nulls"]==3
    assert audit["formula_cells"]==2
    assert "order_id" in audit["leading_zero_cols"]
    assert "status" in audit["constant_cols"]
    assert 0<=audit["score"]<=100


def test_normalize_headers_handles_blank_and_duplicate_collisions():
    mapping=normalize_headers(["", "   ", "Customer Name", "customer_name", "Customer-Name!"])
    assert mapping[""]=="col"
    assert mapping["   "]=="col_2"
    assert mapping["Customer Name"]=="customer_name"
    assert mapping["customer_name"]=="customer_name_2"
    assert mapping["Customer-Name!"]=="customer_name_3"


def test_audit_header_only_csv_has_zero_rows():
    df, meta=load_table_bytes(b"Order ID,Amount\n", "header_only.csv")
    audit=audit_table(df, meta)
    assert audit["rows"]==0
    assert audit["cols"]==2
    assert audit["hidden_nulls"]==0
    assert audit["duplicate_rows"]==0
    assert [c["type"] for c in audit["columns"]]==["empty", "empty"]
