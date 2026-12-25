from pathlib import Path

from tidyforge.loader import load_table, load_table_bytes

SAMPLE=Path(__file__).resolve().parent.parent / "samples" / "messy_sales.csv"


def test_load_sample_detects_semicolon_and_preserves_zeros():
    df, meta=load_table(SAMPLE)
    assert meta["delimiter"]==";"
    assert len(df)==5
    assert df.iloc[0, 0]=="00412"


def test_load_utf8_bom():
    raw="\ufeffid;name\n001;Ali\n".encode("utf-8")
    df, meta=load_table_bytes(raw, "bom.csv")
    assert meta["encoding"]=="utf-8-sig"
    assert meta["delimiter"]==";"
    assert list(df.columns)==["id", "name"]
    assert df.loc[0, "id"]=="001"
