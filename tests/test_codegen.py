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


def test_extra_null_tokens_flow_through_clean_codegen_and_cli(tmp_path):
    from tidyforge.cli import main

    csv_in=tmp_path / "custom_nulls.csv"
    csv_in.write_text("id,note\n1,TBD\n2,missing\n3,N/R\n4,keep\n", encoding="utf-8")
    out_dir=tmp_path / "out"

    rc=main(["clean", str(csv_in), "--out", str(out_dir), "--null-tokens", "TBD,missing,N/R"])
    assert rc==0

    cleaned_text=(out_dir / "clean_custom_nulls.csv").read_text(encoding="utf-8")
    assert cleaned_text.splitlines()==["id,note", "1,", "2,", "3,", "4,keep"]

    script=(out_dir / "cleaning_pipeline.py").read_text(encoding="utf-8")
    assert ast.parse(script) is not None
    assert "'tbd'" in script
    assert "'missing'" in script
    assert "'n/r'" in script

    rc_ins=main(["inspect", str(csv_in), "--null-tokens", "TBD,missing,N/R"])
    assert rc_ins==0
