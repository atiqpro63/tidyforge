import ast
from pathlib import Path

from tidyforge.auditor import audit_table
from tidyforge.codegen import clean_dataframe, generate_pipeline_script
from tidyforge.loader import load_table

SAMPLE=Path(__file__).resolve().parent.parent / "samples" / "messy_sales.csv"


def test_clean_dataframe_repairs_and_protects():
    df, meta=load_table(SAMPLE)
    audit=audit_table(df, meta)
    cleaned=clean_dataframe(df, audit)
    assert len(cleaned)==4
    assert "order_id" in cleaned.columns
    assert cleaned.loc[0, "order_id"]=="00412"
    assert cleaned.loc[0, "notes"]=="'=1+1"
    assert cleaned.loc[1, "amount"]=="-45.20"
    assert cleaned.loc[2, "amount"]==""


def test_generated_script_is_valid_python():
    df, meta=load_table(SAMPLE)
    audit=audit_table(df, meta)
    script=generate_pipeline_script(meta, audit)
    tree=ast.parse(script)
    assert tree is not None
