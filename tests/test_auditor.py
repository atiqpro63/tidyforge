from pathlib import Path

from tidyforge.auditor import audit_table, is_formula_risk
from tidyforge.loader import load_table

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
