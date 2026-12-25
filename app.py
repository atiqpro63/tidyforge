from html import escape
from pathlib import Path

import streamlit as st

from tidyforge.auditor import audit_table
from tidyforge.codegen import clean_dataframe, generate_pipeline_script
from tidyforge.loader import load_table_bytes
from tidyforge.reporter import build_audit_report

SAMPLE_PATH=Path(__file__).resolve().parent / "samples" / "messy_sales.csv"

st.set_page_config(
    page_title="tidyforge",
    page_icon="🧹",
    layout="wide",
)

CSS="""
<style>
#MainMenu, footer {visibility: hidden;}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"] {
    background: #0D1526;
    border-right: 1px solid #1E293B;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1180px;
}
.tf-hero {
    background:
        radial-gradient(circle at top right, rgba(20, 184, 166, 0.16), transparent 46%),
        linear-gradient(135deg, #111C30 0%, #0B202A 100%);
    border: 1px solid #1E293B;
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 24px;
}
.tf-badge {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #2DD4BF;
    background: rgba(20, 184, 166, 0.12);
    border: 1px solid rgba(45, 212, 191, 0.35);
    border-radius: 999px;
    padding: 4px 12px;
    margin-bottom: 12px;
}
.tf-title {
    font-size: 2.5rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    color: #F8FAFC;
    margin: 0 0 8px 0;
    line-height: 1.12;
}
.tf-title span {
    background: linear-gradient(90deg, #2DD4BF, #38BDF8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.tf-sub {
    color: #94A3B8;
    font-size: 1.02rem;
    margin: 0 0 18px 0;
    max-width: 680px;
    line-height: 1.55;
}
.tf-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.tf-chip {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.78rem;
    color: #CBD5E1;
    background: rgba(15, 23, 42, 0.75);
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 4px 10px;
}
.tf-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    color: #64748B;
    margin: 4px 0 8px 0;
}
.tf-sample-card {
    background: #131C2E;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}
.tf-sample-card p {
    color: #94A3B8;
    font-size: 0.85rem;
    margin: 0;
    line-height: 1.45;
}
.tf-sample-card code {
    color: #2DD4BF;
    font-size: 0.82rem;
}
.tf-feature-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    margin-top: 18px;
}
.tf-feature {
    background: #131C2E;
    border: 1px solid #1E293B;
    border-radius: 14px;
    padding: 18px 20px;
}
.tf-step {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.72rem;
    font-weight: 700;
    color: #2DD4BF;
    margin-bottom: 6px;
}
.tf-feature h4 {
    color: #F1F5F9;
    font-size: 1rem;
    margin: 0 0 6px 0;
}
.tf-feature p {
    color: #94A3B8;
    font-size: 0.86rem;
    margin: 0;
    line-height: 1.5;
}
.tf-file-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: #0F172A;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 10px 16px;
    margin: 18px 0 14px 0;
}
.tf-file-name {
    color: #F8FAFC;
    font-weight: 600;
    font-size: 0.92rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}
.tf-file-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    color: #94A3B8;
    font-size: 0.82rem;
}
.tf-pill {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #38BDF8;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 999px;
    padding: 2px 9px;
}
.tf-dash {
    display: grid;
    grid-template-columns: 1.35fr repeat(3, 1fr);
    gap: 14px;
    margin-bottom: 22px;
}
.tf-score-card {
    background: #131C2E;
    border: 1px solid #1E293B;
    border-radius: 14px;
    padding: 16px 18px;
    display: flex;
    align-items: center;
    gap: 16px;
}
.tf-ring {
    width: 78px;
    height: 78px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.tf-ring-inner {
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background: #131C2E;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}
.tf-ring-val {
    font-size: 1.25rem;
    font-weight: 800;
    color: #F8FAFC;
    line-height: 1;
}
.tf-ring-max {
    font-size: 0.65rem;
    color: #64748B;
    margin-top: 2px;
}
.tf-score-info {
    display: flex;
    flex-direction: column;
    gap: 6px;
}
.tf-kpi {
    background: #131C2E;
    border: 1px solid #1E293B;
    border-top: 2px solid #14B8A6;
    border-radius: 14px;
    padding: 16px 18px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    transition: border-color 0.15s ease;
}
.tf-kpi:hover {
    border-color: #14B8A6;
}
.tf-kpi-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #64748B;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.tf-kpi-val {
    font-size: 1.55rem;
    font-weight: 800;
    color: #F8FAFC;
    line-height: 1.15;
}
.tf-kpi-sub {
    font-size: 0.8rem;
    color: #94A3B8;
    margin-top: 4px;
}
.tf-dl-card {
    background: #131C2E;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 8px;
}
.tf-dl-card strong {
    display: block;
    color: #F1F5F9;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.84rem;
    margin-bottom: 4px;
}
.tf-dl-card span {
    color: #94A3B8;
    font-size: 0.8rem;
}
.tf-side-brand {
    font-size: 1.35rem;
    font-weight: 800;
    color: #F8FAFC;
    margin-bottom: 2px;
}
.tf-side-brand span {
    color: #2DD4BF;
}
.tf-side-ver {
    display: inline-block;
    font-size: 0.68rem;
    font-weight: 700;
    color: #94A3B8;
    border: 1px solid #334155;
    border-radius: 999px;
    padding: 1px 8px;
    margin-bottom: 14px;
}
.tf-side-list {
    margin: 0;
    padding-left: 16px;
    color: #CBD5E1;
    font-size: 0.85rem;
    line-height: 1.75;
}
.tf-footer {
    text-align: center;
    color: #64748B;
    font-size: 0.8rem;
    margin-top: 32px;
    padding-top: 16px;
    border-top: 1px solid #1E293B;
}
.tf-footer a {
    color: #2DD4BF;
    text-decoration: none;
}
[data-testid="stFileUploaderDropzone"] {
    background: #131C2E;
    border: 1.5px dashed #334155;
    border-radius: 12px;
    padding: 20px;
    transition: border-color 0.15s ease, background 0.15s ease;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #14B8A6;
    background: #162238;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #131C2E;
    border-color: #1E293B;
    border-radius: 14px;
    padding: 6px 10px;
}
.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    font-weight: 600;
    transition: border-color 0.15s ease, background 0.15s ease;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #0D9488, #0284C7);
    border: none;
    color: #F8FAFC;
}
.stDownloadButton > button {
    background: #131C2E;
    border: 1px solid #334155;
    color: #F1F5F9;
}
.stDownloadButton > button:hover {
    border-color: #14B8A6;
    color: #2DD4BF;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #1E293B;
    margin-bottom: 12px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 8px 18px;
    color: #94A3B8;
}
.stTabs [aria-selected="true"] {
    color: #2DD4BF;
    font-weight: 700;
}
@media (max-width: 900px) {
    .tf-dash, .tf-feature-grid {
        grid-template-columns: 1fr;
    }
}
</style>
"""

SIDEBAR_HTML="""
<div class="tf-side-brand">tidy<span>forge</span></div>
<div class="tf-side-ver">v0.1.0 &middot; MIT License</div>
<div class="tf-label">HOW IT WORKS</div>
<ol class="tf-side-list">
<li>Drop a CSV or Excel file</li>
<li>Review the Health Score &amp; diff</li>
<li>Export clean data + Python script</li>
</ol>
<div class="tf-label" style="margin-top: 18px;">WHAT IT CATCHES</div>
<ul class="tf-side-list">
<li>Encoding &amp; UTF-8 BOM traps</li>
<li>Non-comma delimiters</li>
<li>Hidden null placeholders</li>
<li>Leading-zero IDs &amp; codes</li>
<li>Excel formula injection</li>
<li>Messy headers &amp; duplicates</li>
</ul>
<div class="tf-label" style="margin-top: 18px;">PRIVACY</div>
<p style="color: #94A3B8; font-size: 0.82rem; line-height: 1.5; margin: 0;">
Files are processed strictly in memory. For zero-network offline use, run the CLI locally.
</p>
"""

HERO_HTML="""
<div class="tf-hero">
<div class="tf-badge">OFFLINE-FIRST &middot; ZERO DATA STORAGE</div>
<h1 class="tf-title">tidy<span>forge</span></h1>
<p class="tf-sub">Audit messy CSV and Excel files, catch hidden data traps, and export a clean copy alongside a reproducible Pandas pipeline in seconds.</p>
<div class="tf-chips">
<span class="tf-chip">clean_&lt;file&gt;.csv</span>
<span class="tf-chip">cleaning_pipeline.py</span>
<span class="tf-chip">AUDIT_REPORT.md</span>
</div>
</div>
"""

EMPTY_HTML="""
<div class="tf-feature-grid">
<div class="tf-feature">
<div class="tf-step">01 / AUDIT</div>
<h4>Health Score &amp; Checks</h4>
<p>Detects encoding issues, delimiter mismatches, hidden nulls, constant columns, and unsafe formula prefixes.</p>
</div>
<div class="tf-feature">
<div class="tf-step">02 / CLEAN</div>
<h4>Non-Destructive Fixes</h4>
<p>Normalizes headers, trims whitespace, removes duplicates, and keeps leading-zero IDs safely as text.</p>
</div>
<div class="tf-feature">
<div class="tf-step">03 / EXPORT</div>
<h4>Reproducible Script</h4>
<p>Generates a standalone commented Pandas script and Markdown audit report you can commit straight to Git.</p>
</div>
</div>
"""

FOOTER_HTML="""
<div class="tf-footer">
tidyforge &middot; Built by <a href="https://github.com/atiqpro63/tidyforge" target="_blank">atiqpro63</a> &middot; MIT License
</div>
"""

st.markdown(CSS, unsafe_allow_html=True)

with st.sidebar:
    st.markdown(SIDEBAR_HTML, unsafe_allow_html=True)
    st.markdown("---")
    st.link_button(
        "View Source on GitHub",
        "https://github.com/atiqpro63/tidyforge",
        use_container_width=True,
    )

st.markdown(HERO_HTML, unsafe_allow_html=True)

if "use_sample" not in st.session_state:
    st.session_state["use_sample"]=False

col_up, col_btn=st.columns([2.7, 1.3])
with col_up:
    st.markdown('<div class="tf-label">UPLOAD DATASET (.CSV, .XLSX, .XLS)</div>', unsafe_allow_html=True)
    uploaded=st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        label_visibility="collapsed",
    )
with col_btn:
    st.markdown('<div class="tf-label">NO FILE HANDY?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tf-sample-card"><p>Load <code>samples/messy_sales.csv</code> to preview scoring, cleaning, and exports.</p></div>',
        unsafe_allow_html=True,
    )
    if st.button("Try built-in messy sample", type="primary", use_container_width=True):
        st.session_state["use_sample"]=True

raw_bytes=None
filename=None
using_sample=False
if uploaded is not None:
    st.session_state["use_sample"]=False
    raw_bytes=uploaded.getvalue()
    filename=uploaded.name
elif st.session_state["use_sample"] and SAMPLE_PATH.exists():
    raw_bytes=SAMPLE_PATH.read_bytes()
    filename=SAMPLE_PATH.name
    using_sample=True

if raw_bytes is None:
    st.markdown(EMPTY_HTML, unsafe_allow_html=True)
    st.markdown(FOOTER_HTML, unsafe_allow_html=True)
    st.stop()

df, meta=load_table_bytes(raw_bytes, filename)
audit=audit_table(df, meta)
cleaned=clean_dataframe(df, audit)
script_py=generate_pipeline_script(meta, audit)
report_md=build_audit_report(meta, audit, rows_after=len(cleaned))
stem=Path(filename).stem

if using_sample:
    _, clr_col=st.columns([5, 1])
    with clr_col:
        if st.button("Clear sample", use_container_width=True):
            st.session_state["use_sample"]=False
            st.rerun()

safe_name=escape(filename)
size_kb=len(raw_bytes) / 1024
sample_pill='<span class="tf-pill">SAMPLE</span>' if using_sample else ""
st.markdown(
    f'<div class="tf-file-bar">'
    f'<span class="tf-file-name">{safe_name}</span>'
    f'<span class="tf-file-meta">{sample_pill}<span>{size_kb:.1f} KB</span>'
    f'<span>&middot;</span><span>{audit["rows"]} rows &times; {len(df.columns)} cols</span></span>'
    f'</div>',
    unsafe_allow_html=True,
)

score=audit["score"]
score_clamped=max(0.0, min(100.0, float(score)))
deg=round(score_clamped * 3.6, 1)
if score_clamped >= 85:
    ring_color, score_label, badge_bg="#10B981", "Healthy", "rgba(16, 185, 129, 0.14)"
elif score_clamped >= 60:
    ring_color, score_label, badge_bg="#F59E0B", "Needs Attention", "rgba(245, 158, 11, 0.14)"
else:
    ring_color, score_label, badge_bg="#F43F5E", "Critical Issues", "rgba(244, 63, 94, 0.14)"

rows_removed=audit["rows"] - len(cleaned)
rows_note=f"{rows_removed} removed" if rows_removed > 0 else "No rows dropped"

DASH_HTML=f"""
<div class="tf-dash">
<div class="tf-score-card">
<div class="tf-ring" style="background: conic-gradient({ring_color} {deg}deg, #1E293B 0deg);">
<div class="tf-ring-inner">
<span class="tf-ring-val">{score}</span>
<span class="tf-ring-max">/100</span>
</div>
</div>
<div class="tf-score-info">
<span class="tf-kpi-label" style="margin:0;">Health Score</span>
<span style="display:inline-block;width:fit-content;font-size:0.74rem;font-weight:700;color:{ring_color};background:{badge_bg};border:1px solid {ring_color};border-radius:999px;padding:2px 10px;">{score_label}</span>
</div>
</div>
<div class="tf-kpi">
<span class="tf-kpi-label">Rows Cleaned</span>
<span class="tf-kpi-val">{audit["rows"]} &rarr; {len(cleaned)}</span>
<span class="tf-kpi-sub">{rows_note}</span>
</div>
<div class="tf-kpi" style="border-top-color:#38BDF8;">
<span class="tf-kpi-label">Hidden Nulls</span>
<span class="tf-kpi-val">{audit["hidden_nulls"]}</span>
<span class="tf-kpi-sub">Normalized cleanly</span>
</div>
<div class="tf-kpi" style="border-top-color:#F59E0B;">
<span class="tf-kpi-label">Formula Risks</span>
<span class="tf-kpi-val">{audit["formula_cells"]}</span>
<span class="tf-kpi-sub">Cells made safe</span>
</div>
</div>
"""
st.markdown(DASH_HTML, unsafe_allow_html=True)

tab_prev, tab_rep, tab_code=st.tabs(
    ["Before vs. After", "Audit Report", "Generated Python Script"]
)
with tab_prev:
    c1, c2=st.columns(2)
    with c1:
        st.subheader("Raw Input")
        st.caption(f"Showing first {min(50, len(df))} of {len(df)} rows")
        st.dataframe(df.head(50), use_container_width=True)
    with c2:
        st.subheader("Cleaned Output")
        st.caption(f"Showing first {min(50, len(cleaned))} of {len(cleaned)} rows")
        st.dataframe(cleaned.head(50), use_container_width=True)

with tab_rep:
    with st.container(border=True):
        st.markdown(report_md)

with tab_code:
    st.caption("Standalone Pandas script — runs locally with zero dependency on tidyforge.")
    st.code(script_py, language="python")

st.markdown('<div class="tf-label" style="margin-top: 24px;">EXPORT ARTIFACTS</div>', unsafe_allow_html=True)
d1, d2, d3=st.columns(3)
with d1:
    st.markdown(
        f'<div class="tf-dl-card"><strong>clean_{escape(stem)}.csv</strong>'
        '<span>Cleaned dataset with safe cells and preserved IDs.</span></div>',
        unsafe_allow_html=True,
    )
    st.download_button(
        "Download Cleaned CSV",
        data=cleaned.to_csv(index=False, encoding="utf-8").encode("utf-8"),
        file_name=f"clean_{stem}.csv",
        mime="text/csv",
        use_container_width=True,
    )
with d2:
    st.markdown(
        '<div class="tf-dl-card"><strong>cleaning_pipeline.py</strong>'
        '<span>Commented Pandas script reproducing every fix.</span></div>',
        unsafe_allow_html=True,
    )
    st.download_button(
        "Download Python Script",
        data=script_py.encode("utf-8"),
        file_name="cleaning_pipeline.py",
        mime="text/x-python",
        use_container_width=True,
    )
with d3:
    st.markdown(
        '<div class="tf-dl-card"><strong>AUDIT_REPORT.md</strong>'
        '<span>Health Score table and LLM-ready schema digest.</span></div>',
        unsafe_allow_html=True,
    )
    st.download_button(
        "Download Audit Report",
        data=report_md.encode("utf-8"),
        file_name="AUDIT_REPORT.md",
        mime="text/markdown",
        use_container_width=True,
    )

st.markdown(FOOTER_HTML, unsafe_allow_html=True)
