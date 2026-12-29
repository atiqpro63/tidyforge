from pathlib import Path

from tidyforge.auditor import audit_table, is_formula_risk, normalize_headers
from tidyforge.loader import load_table

SAMPLE=Path(__file__).resolve().parent.parent / "samples" / "messy_sales.csv"


def test_formula_risk_ignores_negative_numbers():
    assert is_formula_risk("=1+1") is True
    assert is_formula_risk("@SUM(A1)") is True
    assert is_formula_risk("-cmd|test") is True
    assert is_formula_risk("-45.20") is False
    assert is_formula_risk("--") is False


def test_normalize_headers_suffixes_duplicate_slugs():
    mapping = normalize_headers(["Col", "col", "COL ", "col_2", "", "!!!", "A B"])
    assert mapping["Col"] == "col"
    assert mapping["col"] == "col_2"
    assert mapping["COL "] == "col_3"
    assert mapping["col_2"] == "col_2_2"
    assert mapping[""] == "col_4"
    assert mapping["!!!"] == "col_5"
    assert mapping["A B"] == "a_b"
    assert len(set(mapping.values())) == len(mapping)


def test_audit_handles_empty_frame():
    import pandas as pd

    df = pd.DataFrame({"id": pd.Series(dtype=str), "name": pd.Series(dtype=str)})
    audit = audit_table(df, {"warnings": []})
    assert audit["rows"] == 0
    assert audit["cols"] == 2
    assert audit["duplicate_rows"] == 0
    assert audit["hidden_nulls"] == 0
    assert audit["constant_cols"] == []
    assert 0 <= audit["score"] <= 100


def test_audit_detects_all_sample_issues():
    df, meta=load_table(SAMPLE)
    audit=audit_table(df, meta)
    assert audit["duplicate_rows"]==1
    assert audit["hidden_nulls"]==3
    assert audit["formula_cells"]==2
    assert "order_id" in audit["leading_zero_cols"]
    assert "status" in audit["constant_cols"]
    assert 0<=audit["score"]<=100
