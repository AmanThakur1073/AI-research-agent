from pathlib import Path
import sqlite3

import streamlit as st

from research_memory import list_recent_runs
from run_research_report import main as run_report


st.set_page_config(page_title="AI Research Agent", page_icon="📚", layout="wide")
st.title("AI Research Agent")
st.caption("Plan research, review evidence and generate a referenced report.")

with st.form("research"):
    objective = st.text_area(
        "Research objective",
        placeholder="Compare Agentic RAG and traditional RAG architectures",
        max_chars=2000,
    )
    rounds = st.number_input("Follow-up rounds", min_value=0, max_value=5, value=1)
    reuse = st.checkbox("Reuse saved evidence for this objective")
    submitted = st.form_submit_button("Start research", type="primary")

if submitted:
    objective = objective.strip()
    if len(objective) < 15:
        st.error("Enter an objective with at least 15 characters.")
    else:
        with st.status("Starting research", expanded=True) as status:
            def progress(stage):
                status.update(label=stage)
                st.write(stage)

            def on_report(path, text):
                st.session_state["latest_report"] = text
                st.session_state["latest_name"] = path.name

            try:
                result = run_report(
                    objective=objective,
                    max_rounds=int(rounds),
                    reuse_evidence=reuse,
                    progress=progress,
                    on_report=on_report,
                )
            except Exception as error:
                status.update(label="Research failed", state="error")
                st.error(f"Research failed ({type(error).__name__}). Check the terminal for details.")
            else:
                if result == 0:
                    status.update(label="Report completed", state="complete")
                else:
                    status.update(label="Research could not finish", state="error")
                    st.error("Research could not finish. Check the terminal for details.")

if "latest_report" in st.session_state:
    st.subheader("Latest report")
    st.download_button(
        "Download Markdown",
        st.session_state["latest_report"],
        file_name=st.session_state["latest_name"],
        mime="text/markdown",
    )
    st.markdown(st.session_state["latest_report"])

st.divider()
st.subheader("Research history")
try:
    runs = list_recent_runs()
except (sqlite3.Error, OSError):
    runs = []
    st.warning("Research history could not be loaded.")

if runs:
    selected = st.selectbox(
        "Saved session",
        runs,
        format_func=lambda r: f"{r['created_at'][:10]} — {r['objective'][:75]}",
    )
    path = Path(selected["report_path"])
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        st.download_button("Download saved report", text, file_name=path.name,
                           mime="text/markdown", key="history_download")
        with st.expander("View saved report"):
            st.markdown(text)
    else:
        st.info("The saved report file is no longer at its original location.")
else:
    st.info("Completed research sessions will appear here.")
