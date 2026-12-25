import io
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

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


def test_load_header_only_and_empty_csv():
    df, meta=load_table_bytes(b"order_id,amount,status\n", "header_only.csv")
    assert list(df.columns)==["order_id", "amount", "status"]
    assert len(df)==0
    assert meta["delimiter"]==","

    with pytest.raises(pd.errors.EmptyDataError):
        load_table_bytes(b"", "empty.csv")


def test_load_xlsx_generated_in_memory():
    wb=openpyxl.Workbook()
    ws=wb.active
    ws.append(["Order ID", "Customer Name", "Amount"])
    ws.append(["00412", "Alice", "125.50"])
    ws.append(["00413", "Bob", "N/A"])
    buf=io.BytesIO()
    wb.save(buf)

    df, meta=load_table_bytes(buf.getvalue(), "orders.xlsx")
    assert meta["encoding"]=="xlsx"
    assert meta["sheet"]==0
    assert meta["file"]=="orders.xlsx"
    assert list(df.columns)==["Order ID", "Customer Name", "Amount"]
    assert len(df)==2
    assert df.loc[0, "Order ID"]=="00412"
    assert df.loc[1, "Amount"]=="N/A"
