import csv
import io
from pathlib import Path

import pandas as pd
from charset_normalizer import from_bytes

SUPPORTED_DELIMS=",;\t|"


def _detect_encoding(raw):
    if raw.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    match=from_bytes(raw[:65536]).best()
    if match and match.encoding:
        return match.encoding
    return "latin-1"


def _detect_delimiter(sample, warnings):
    lines=[ln for ln in sample.splitlines() if ln.strip()][:20]
    probe="\n".join(lines)
    if not probe:
        return ","
    try:
        return csv.Sniffer().sniff(probe, delimiters=SUPPORTED_DELIMS).delimiter
    except csv.Error:
        counts={d: lines[0].count(d) for d in SUPPORTED_DELIMS}
        best=max(counts, key=counts.get)
        if counts[best]>0:
            warnings.append(f"Sniffer fallback picked delimiter {best!r} from header counts.")
            return best
        warnings.append("Could not detect delimiter; defaulted to ','.")
        return ","


def load_table_bytes(raw, filename="input.csv"):
    ext=Path(filename).suffix.lower()
    meta={"file": Path(filename).name, "encoding": None, "delimiter": None, "sheet": None, "warnings": []}
    if ext in {".xlsx", ".xls"}:
        meta["encoding"]="xlsx"
        meta["sheet"]=0
        df=pd.read_excel(io.BytesIO(raw), sheet_name=0, dtype=str, keep_default_na=False)
        return df, meta

    enc=_detect_encoding(raw)
    meta["encoding"]=enc
    sample=raw[:8192].decode(enc, errors="replace")
    delim=_detect_delimiter(sample, meta["warnings"])
    meta["delimiter"]=delim

    try:
        df=pd.read_csv(
            io.BytesIO(raw),
            encoding=enc,
            sep=delim,
            dtype=str,
            keep_default_na=False,
            on_bad_lines="warn",
        )
    except pd.errors.EmptyDataError:
        meta["warnings"].append("File is empty; returning an empty table.")
        return pd.DataFrame(dtype=str), meta
    return df, meta


def load_table(path):
    p=Path(path)
    return load_table_bytes(p.read_bytes(), p.name)
