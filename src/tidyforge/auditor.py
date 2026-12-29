import re

NULL_TOKENS={"", "n/a", "na", "null", "none", "-", "--", "?", "nan", "nil", "undefined"}
FORMULA_PREFIXES=("=", "+", "@", "\t", "\r")
NEG_NUM_RE=re.compile(r"^-\d+(\.\d+)?$")
LEAD_ZERO_RE=re.compile(r"^0\d+$")
INT_RE=re.compile(r"^-?\d+$")
FLOAT_RE=re.compile(r"^-?\d+\.\d+$")
DATE_RE=re.compile(r"^(\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})$")


def normalize_headers(columns):
    mapping={}
    used=set()
    for raw_col in columns:
        col_str=str(raw_col)
        slug=re.sub(r"[^a-zA-Z0-9]+", "_", col_str.strip()).strip("_").lower()
        if not slug:
            slug="col"
        final=slug
        suffix=1
        while final in used:
            suffix+=1
            final=f"{slug}_{suffix}"
        used.add(final)
        mapping[col_str]=final
    return mapping


def parse_null_tokens(raw):
    if not raw:
        return set()
    if isinstance(raw, str):
        items=raw.split(",")
    else:
        items=raw
    return {str(tok).strip().lower() for tok in items if str(tok).strip()}


def resolve_null_tokens(extra_null_tokens=None):
    return set(NULL_TOKENS) | parse_null_tokens(extra_null_tokens)


def is_formula_risk(val, null_tokens=None):
    tokens=NULL_TOKENS if null_tokens is None else null_tokens
    s=str(val)
    if not s or s.strip().lower() in tokens:
        return False
    if s[0] in FORMULA_PREFIXES:
        return True
    return s[0]=="-" and not NEG_NUM_RE.match(s.strip())


def _infer_type(values, is_lead_zero):
    if is_lead_zero:
        return "id_string"
    if not values:
        return "empty"
    if all(INT_RE.match(v) for v in values):
        return "int"
    if all(INT_RE.match(v) or FLOAT_RE.match(v) for v in values):
        return "float"
    date_hits=sum(1 for v in values if DATE_RE.match(v))
    if date_hits/len(values)>=0.8:
        return "date"
    return "string"


def audit_table(df, meta, extra_null_tokens=None):
    effective_nulls=resolve_null_tokens(extra_null_tokens)
    rows, cols=df.shape
    header_map=normalize_headers(df.columns)
    messy_headers=[k for k, v in header_map.items() if k!=v]

    total_cells=max(1, rows*cols)
    hidden_nulls=0
    whitespace_cells=0
    formula_cells=0
    leading_zero_cols=[]
    constant_cols=[]
    columns_info=[]

    for col in df.columns:
        series=df[col].astype(str)
        stripped=series.map(lambda x: x.strip())
        ws_count=int((series!=stripped).sum())
        whitespace_cells+=ws_count

        null_mask = stripped.map(lambda x: x.lower() in effective_nulls)
        null_count = int(null_mask.sum()) if len(null_mask) else 0
        hidden_nulls += null_count

        non_null=stripped[~null_mask].tolist()
        unique_non_null=set(non_null)
        if rows>1 and len(unique_non_null)==1:
            constant_cols.append(header_map[str(col)])

        has_lead_zero=any(LEAD_ZERO_RE.match(v) for v in non_null)
        if has_lead_zero:
            leading_zero_cols.append(header_map[str(col)])

        formula_hits = int(
            series.map(lambda v: is_formula_risk(v, null_tokens=effective_nulls)).sum()
        ) if len(series) else 0
        formula_cells += formula_hits

        examples=[]
        for val in non_null:
            short=val[:24]
            if short not in examples:
                examples.append(short)
            if len(examples)>=2:
                break

        columns_info.append({
            "raw_name": str(col),
            "clean_name": header_map[str(col)],
            "type": _infer_type(non_null, has_lead_zero),
            "null_count": null_count,
            "null_pct": round((null_count/max(1, rows))*100, 1),
            "unique_count": len(unique_non_null),
            "leading_zero_id": has_lead_zero,
            "formula_risks": formula_hits,
            "examples": examples,
        })

    dup_rows=int(df.duplicated().sum())
    null_ratio=hidden_nulls/total_cells
    dup_ratio=dup_rows/max(1, rows)

    penalty=(
        min(25.0, null_ratio*100*0.5)
        + min(20.0, dup_ratio*100*1.0)
        + min(15.0, len(messy_headers)*3.0)
        + min(20.0, formula_cells*5.0)
        + min(10.0, len(constant_cols)*5.0)
        + min(10.0, len(meta.get("warnings", []))*5.0)
    )
    score=max(0, round(100.0-penalty))

    return {
        "rows": rows,
        "cols": cols,
        "score": score,
        "header_map": header_map,
        "messy_headers": messy_headers,
        "hidden_nulls": hidden_nulls,
        "whitespace_cells": whitespace_cells,
        "duplicate_rows": dup_rows,
        "formula_cells": formula_cells,
        "leading_zero_cols": leading_zero_cols,
        "constant_cols": constant_cols,
        "warnings": list(meta.get("warnings", [])),
        "null_tokens": sorted(effective_nulls),
        "columns": columns_info,
    }
