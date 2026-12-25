def build_audit_report(meta, audit, rows_after=None):
    delim=repr(meta.get("delimiter")) if meta.get("delimiter") else "n/a"
    after_text=f" -> **{rows_after}** after dedupe" if rows_after is not None else ""
    lines=[
        f"# tidyforge Audit Report: `{meta.get('file', 'input')}`",
        "",
        f"- **Data Health Score:** **{audit['score']}/100**",
        f"- **Shape:** {audit['rows']} rows x {audit['cols']} columns{after_text}",
        f"- **Detected Encoding:** `{meta.get('encoding')}`",
        f"- **Detected Delimiter:** `{delim}`",
        "",
        "## Issues & Actions",
        "",
        "| Check | Count / Details | Action Taken |",
        "| :--- | :--- | :--- |",
        f"| Messy headers | {len(audit['messy_headers'])} | Normalized to `snake_case` |",
        f"| Whitespace-padded cells | {audit['whitespace_cells']} | Stripped leading/trailing spaces |",
        f"| Hidden null tokens | {audit['hidden_nulls']} | Normalized to empty string |",
        f"| Exact duplicate rows | {audit['duplicate_rows']} | Dropped during clean |",
        f"| Formula-injection risks | {audit['formula_cells']} | Prefixed with leading `'` |",
        f"| Leading-zero ID columns | {', '.join(audit['leading_zero_cols']) or 'None'} | Kept as text strings |",
        f"| Constant columns | {', '.join(audit['constant_cols']) or 'None'} | Flagged for review |",
        "",
    ]

    if audit["warnings"]:
        lines.extend(["## Loader Warnings", ""])
        for w in audit["warnings"]:
            lines.append(f"- {w}")
        lines.append("")

    lines.extend([
        "## LLM-Ready Schema Digest",
        "",
        "Paste the compact block below into an AI assistant without sharing full raw rows:",
        "",
        "```text",
        f"table={meta.get('file', 'input')} rows={audit['rows']} cols={audit['cols']} score={audit['score']}/100",
    ])
    for col in audit["columns"]:
        ex=", ".join(repr(x) for x in col["examples"]) if col["examples"] else "none"
        lines.append(
            f"- {col['clean_name']} ({col['type']}): "
            f"null={col['null_pct']}%, unique={col['unique_count']}, ex=[{ex}]"
        )
    lines.extend(["```", ""])
    return "\n".join(lines)
