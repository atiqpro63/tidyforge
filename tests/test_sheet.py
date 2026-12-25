import io

import pandas as pd

from tidyforge.loader import load_table_bytes, sheet_names


def workbook():
    buf = io.BytesIO()
    with pd.ExcelWriter(buf) as writer:
        pd.DataFrame({"a": [1]}).to_excel(writer, sheet_name="First", index=False)
        pd.DataFrame({"b": [2, 3]}).to_excel(writer, sheet_name="Second", index=False)
    return buf.getvalue()


def test_sheet_names_and_selection():
    raw = workbook()
    assert sheet_names(raw) == ["First", "Second"]
    df, meta = load_table_bytes(raw, "book.xlsx", sheet="Second")
    assert list(df.columns) == ["b"]
    assert meta["sheet"] == "Second"
    df2, _ = load_table_bytes(raw, "book.xlsx")
    assert list(df2.columns) == ["a"]
