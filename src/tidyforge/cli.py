import argparse
import json
import sys
from pathlib import Path

from .auditor import audit_table
from .codegen import clean_dataframe, generate_pipeline_script
from .loader import load_table
from .reporter import build_audit_report


def _print_summary(meta, audit, rows_after=None):
    print(f"File: {meta['file']} | Encoding: {meta['encoding']} | Delimiter: {meta['delimiter']!r}")
    print(f"Health Score: {audit['score']}/100 | Rows: {audit['rows']} | Cols: {audit['cols']}")
    if rows_after is not None:
        print(f"Rows after dedupe: {rows_after}")
    print(
        f"Nulls: {audit['hidden_nulls']} | Duplicates: {audit['duplicate_rows']} | "
        f"Formula risks: {audit['formula_cells']} | Messy headers: {len(audit['messy_headers'])}"
    )


def main(argv=None):
    parser=argparse.ArgumentParser(
        prog="tidyforge",
        description="Offline CSV/Excel auditor, cleaner, and Pandas pipeline generator.",
    )
    sub=parser.add_subparsers(dest="command", required=True)

    p_ins=sub.add_parser("inspect", help="Audit a file without writing outputs.")
    p_ins.add_argument("input", help="Path to CSV or Excel file.")
    p_ins.add_argument(
        "--null-tokens",
        default=None,
        help="Comma-separated extra null placeholders (e.g. 'TBD,missing,N/R').",
    )
    p_ins.add_argument("--json", action="store_true", help="Print audit results as JSON.")
    p_ins.add_argument("--sheet", default=0, help="Excel sheet name or index (default: 0).")


    p_cln=sub.add_parser("clean", help="Clean file and generate script + audit report.")
    p_cln.add_argument("input", help="Path to CSV or Excel file.")
    p_cln.add_argument("--sheet", default=0, help="Excel sheet name or index (default: 0).")
    p_cln.add_argument("--out", default="tidy_out", help="Output folder (default: tidy_out).")
    p_cln.add_argument("--dry-run", action="store_true", help="Preview summary without writing files.")
    p_cln.add_argument(
        "--null-tokens",
        default=None,
        help="Comma-separated extra null placeholders (e.g. 'TBD,missing,N/R').",
    )

    args=parser.parse_args(argv)
    src=Path(args.input)
    if not src.exists():
        print(f"Error: file not found: {src}", file=sys.stderr)
        return 1

    sheet=int(args.sheet) if str(args.sheet).isdigit() else args.sheet
    df, meta=load_table(src, sheet=sheet)
    audit=audit_table(df, meta, extra_null_tokens=args.null_tokens)


    if args.command=="inspect":
        if args.json:
            print(json.dumps({"file": meta, "audit": audit}, indent=2, default=str))
        else:
            _print_summary(meta, audit)
        return 0

    cleaned=clean_dataframe(df, audit, extra_null_tokens=args.null_tokens)
    script=generate_pipeline_script(meta, audit, extra_null_tokens=args.null_tokens)
    report=build_audit_report(meta, audit, rows_after=len(cleaned))

    _print_summary(meta, audit, rows_after=len(cleaned))
    if args.dry_run:
        print("Dry run enabled; no files were written.")
        return 0

    out_dir=Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_out=out_dir/f"clean_{src.stem}.csv"
    py_out=out_dir/"cleaning_pipeline.py"
    md_out=out_dir/"AUDIT_REPORT.md"

    cleaned.to_csv(csv_out, index=False, encoding="utf-8")
    py_out.write_text(script, encoding="utf-8")
    md_out.write_text(report, encoding="utf-8")
    print(f"Wrote: {csv_out}, {py_out}, {md_out}")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
