"""Streamlit user interface for the File Integrity Monitoring System."""
from pathlib import Path
import pandas as pd
import streamlit as st

from database import Database
from file_monitor import scan_directory, create_baseline
from alert_system import summarize, has_alerts

st.set_page_config(page_title="File Integrity Monitor", page_icon="🛡️",
                   layout="wide")

st.title("🛡️ File Integrity Monitoring System")
st.caption("Monitor files using SHA-256 cryptographic hashes and SQLite baselines.")

APP_DIR = Path(__file__).resolve().parent
db_path = APP_DIR / "fim.db"
db = Database(db_path)

with st.sidebar:
    st.header("Scan settings")
    folder = st.text_input("Folder to monitor", value=str(APP_DIR / "sample_files"))
    recursive = st.checkbox("Include subfolders", value=True)
    st.info("The first scan establishes a baseline. Later scans compare file hashes.")

    if st.button("Create / reset baseline", type="primary", use_container_width=True):
        try:
            count, errors = create_baseline(folder, db, recursive)
            st.success(f"Baseline stored for {count} file(s).")
            if errors:
                st.warning("\\n".join(errors[:10]))
        except (OSError, ValueError) as exc:
            st.error(str(exc))

    scan_clicked = st.button("Scan now", use_container_width=True)

if scan_clicked:
    try:
        results, errors = scan_directory(folder, db, recursive)
        st.session_state["last_results"] = results
        st.session_state["last_errors"] = errors
    except (OSError, ValueError) as exc:
        st.error(str(exc))

results = st.session_state.get("last_results", [])
errors = st.session_state.get("last_errors", [])

if results:
    counts = summarize(results)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Unchanged", counts["Unchanged"])
    c2.metric("Modified", counts["Modified"])
    c3.metric("Deleted", counts["Deleted"])
    c4.metric("New files", counts["New file"])

    if has_alerts(results):
        st.warning("Potential integrity changes detected. Review the scan results below.")
    else:
        st.success("No unexpected file changes detected in the latest scan.")

    st.subheader("Latest scan results")
    frame = pd.DataFrame(results)
    st.dataframe(frame, use_container_width=True, hide_index=True)
    csv = frame.to_csv(index=False).encode("utf-8")
    st.download_button("Download scan report (CSV)", csv,
                       file_name="fim_scan_report.csv", mime="text/csv")
elif scan_clicked:
    st.info("No files were found in the selected folder.")

if errors:
    st.subheader("Files that could not be scanned")
    st.dataframe(pd.DataFrame(errors), use_container_width=True, hide_index=True)

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Current stored baseline")
    baselines = list(db.get_baselines().values())
    if baselines:
        baseline_frame = pd.DataFrame(baselines)
        st.dataframe(baseline_frame[["path", "sha256", "file_size", "status", "last_seen"]],
                     use_container_width=True, hide_index=True)
    else:
        st.info("No baseline has been stored yet. Run a scan or create a baseline.")

with right:
    st.subheader("Recent event history")
    events = db.get_events(limit=100)
    if events:
        event_frame = pd.DataFrame(events)
        st.dataframe(event_frame[["scan_time", "path", "event", "details"]],
                     use_container_width=True, hide_index=True)
    else:
        st.info("No events recorded yet.")

st.caption("Security note: protect the SQLite database and application host. "
           "An attacker who can alter both monitored files and the baseline database "
           "may hide changes. Store backups or baselines on a separate trusted system.")
