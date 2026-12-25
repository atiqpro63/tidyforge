from pathlib import Path

import streamlit as st

from tidyforge.auditor import audit_table
from tidyforge.codegen import clean_dataframe, generate_pipeline_script
from tidyforge.loader import load_table_bytes, sheet_names
from tidyforge.reporter import build_audit_report

SAMPLE_PATH=Path(__file__).resolve().parent / "samples" / "messy_sales.csv"

st.set_page_config(page_title="tidyforge", layout="wide")
st.title("tidyforge")
st.caption("Drop in a messy CSV/Excel file to get a cleaned copy, an audit report, and a reproducible Pandas script — 100% offline.")

if "use_sample" not in st.session_state:
    st.session_state["use_sample"]=False

col_up, col_btn=st.columns([3, 1])
with col_up:
    uploaded=st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx", "xls"])
with col_btn:
    st.write("")
    st.write("")
    if st.button("Try built-in messy sample", use_container_width=True):
        st.session_state["use_sample"]=True

raw_bytes=None
filename=None
if uploaded is not None:
    st.session_state["use_sample"]=False
    raw_bytes=uploaded.getvalue()
    filename=uploaded.name
elif st.session_state["use_sample"] and SAMPLE_PATH.exists():
    raw_bytes=SAMPLE_PATH.read_bytes()
    filename=SAMPLE_PATH.name

if raw_bytes is None:
    st.info("Upload a file above or click **Try built-in messy sample** to see tidyforge in action.")
    st.stop()

sheet=0
if filename.lower().endswith((".xlsx", ".xls")):
    names=sheet_names(raw_bytes)
    if len(names)>1:
        sheet=st.selectbox("Sheet", names)
df, meta=load_table_bytes(raw_bytes, filename, sheet=sheet)
audit=audit_table(df, meta)
cleaned=clean_dataframe(df, audit)
script_py=generate_pipeline_script(meta, audit)
report_md=build_audit_report(meta, audit, rows_after=len(cleaned))
stem=Path(filename).stem

m1, m2, m3, m4=st.columns(4)
m1.metric("Health Score", f"{audit['score']}/100")
m2.metric("Rows", f"{audit['rows']} -> {len(cleaned)}")
m3.metric("Hidden Nulls", audit["hidden_nulls"])
m4.metric("Formula Risks Fixed", audit["formula_cells"])

tab_prev, tab_rep, tab_code=st.tabs(["Before vs. After", "Audit Report", "Generated Python Script"])
with tab_prev:
    c1, c2=st.columns(2)
    with c1:
        st.subheader("Raw Input (first 50 rows)")
        st.dataframe(df.head(50), use_container_width=True)
    with c2:
        st.subheader("Cleaned Output (first 50 rows)")
        st.dataframe(cleaned.head(50), use_container_width=True)

with tab_rep:
    st.markdown(report_md)

with tab_code:
    st.code(script_py, language="python")

d1, d2, d3=st.columns(3)
d1.download_button(
    "Download Cleaned CSV",
    data=cleaned.to_csv(index=False, encoding="utf-8").encode("utf-8"),
    file_name=f"clean_{stem}.csv",
    mime="text/csv",
    use_container_width=True,
)
d2.download_button(
    "Download Python Script",
    data=script_py.encode("utf-8"),
    file_name="cleaning_pipeline.py",
    mime="text/x-python",
    use_container_width=True,
)
d3.download_button(
    "Download Audit Report",
    data=report_md.encode("utf-8"),
    file_name="AUDIT_REPORT.md",
    mime="text/markdown",
    use_container_width=True,
)
