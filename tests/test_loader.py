from io import BytesIO
from pathlib import Path

from openpyxl import Workbook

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


def test_load_header_only_csv():
    df, meta=load_table_bytes(b"id;name\n", "empty.csv")
    assert df.shape==(0, 2)
    assert list(df.columns)==["id", "name"]
    assert meta["delimiter"]==";"


def test_load_xlsx_bytes():
    workbook=Workbook()
    workbook.active.append(["id", "name"])
    workbook.active.append(["001", "N/A"])
    workbook.create_sheet("Other").append(["other"])
    with BytesIO() as buffer:
        workbook.save(buffer)
        df, meta=load_table_bytes(buffer.getvalue(), "sample.xlsx")

    assert list(df.columns)==["id", "name"]
    assert df.values.tolist()==[["001", "N/A"]]
    assert meta["encoding"]=="xlsx"
    assert meta["sheet"]==0
    assert meta["delimiter"] is None
