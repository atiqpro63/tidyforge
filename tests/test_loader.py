from pathlib import Path

from tidyforge.loader import load_table, load_table_bytes

SAMPLE=Path(__file__).resolve().parent.parent / "samples" / "messy_sales.csv"


def test_load_sample_detects_semicolon_and_preserves_zeros():
    df, meta=load_table(SAMPLE)
    assert meta["delimiter"]==";"
    assert len(df)==5
    assert df.iloc[0, 0]=="00412"


def test_load_empty_and_header_only_csvs():
    empty_df, empty_meta = load_table_bytes(b"", "empty.csv")
    assert len(empty_df) == 0
    assert empty_meta["delimiter"] == ","

    header_df, header_meta = load_table_bytes(b"id,name\n", "header.csv")
    assert len(header_df) == 0
    assert list(header_df.columns) == ["id", "name"]
    assert header_meta["delimiter"] == ","


def test_load_xlsx_from_memory():
    import io

    import openpyxl

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.append(["id", "name"])
    sheet.append(["001", "Ali"])
    buffer = io.BytesIO()
    workbook.save(buffer)

    df, meta = load_table_bytes(buffer.getvalue(), "inmemory.xlsx")
    assert meta["encoding"] == "xlsx"
    assert meta["sheet"] == 0
    assert list(df.columns) == ["id", "name"]
    assert df.loc[0, "id"] == "001"
    assert df.loc[0, "name"] == "Ali"


def test_load_utf8_bom():
    raw="\ufeffid;name\n001;Ali\n".encode("utf-8")
    df, meta=load_table_bytes(raw, "bom.csv")
    assert meta["encoding"]=="utf-8-sig"
    assert meta["delimiter"]==";"
    assert list(df.columns)==["id", "name"]
    assert df.loc[0, "id"]=="001"
