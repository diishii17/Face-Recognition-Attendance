import logging
logging.getLogger("streamlit.runtime.scriptrunner_utils").setLevel(logging.ERROR)
logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(logging.ERROR)

import streamlit as st
import pandas as pd
import time
from datetime import datetime
from pathlib import Path

st.set_page_config(
    page_title="Attendance Management System",
    page_icon="🧠",
    layout="wide",
)

st.markdown(
    """
    <style>
    body {
        background: #f4f7fb;
        color: #1f2d3d;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .app-title {font-size:56px; font-weight:900; color:#1759c3; margin-bottom:0.4rem; letter-spacing:0.08em; text-transform: uppercase; text-shadow:0 4px 20px rgba(23, 89, 195, 0.20);}
    .app-title span {background: linear-gradient(90deg, #1759c3 0%, #1ca3ff 100%); -webkit-background-clip:text; color:transparent;}
    .app-subtitle {font-size:20px; color:#1759c3; margin-top:0; margin-bottom:1rem; line-height:1.5; font-weight:600;}
    .app-blurb {font-size:16px; color:#1759c3; margin-top:-0.2rem; margin-bottom:1.8rem; font-weight:500;}
    .section-card {background:#ffffff; padding:26px; border-radius:24px; border:1px solid #dbe5f3; box-shadow:0 18px 40px rgba(31, 61, 90, 0.10);}
    .header-divider {width:110px; height:4px; background:#1759c3; border-radius:4px; margin-bottom:18px;}
    .metric-card {background:#ffffff; border-radius:18px; padding:20px 22px; border:1px solid #dfe8f6; box-shadow:0 12px 28px rgba(31, 61, 90, 0.08);}
    .metric-title {font-size:14px; color:#3b4f6f; margin-bottom:8px; letter-spacing:0.04em; text-transform:uppercase;}
    .metric-value {font-size:32px; font-weight:700; color:#152b4f;}
    .table-card {background:#ffffff; border-radius:24px; padding:24px; border:1px solid #dbe8f4; box-shadow:0 16px 36px rgba(31, 61, 90, 0.08); margin-bottom:16px;}
    .attendance-header {font-size:22px; color:#152b4f; margin-bottom:0.3rem;}
    .attendance-subtitle {color:#3a4f6d; margin-top:0; margin-bottom:1rem; line-height:1.6;}
    .note-box {padding: 18px 24px; margin-top: 20px; border-radius: 18px; background: #e7effd; color: #152b4f; border:1px solid #d3dff0;}
    .note-box strong {color:#0e2341;}
    </style>
    <div class="app-title"><span>AI Face Recognition<br>Attendance Dashboard</span></div>
    <div class="app-subtitle">Automated attendance tracking system.</div>
    <div class="app-blurb">View and manage attendance records with real-time updates.</div>
    """,
    unsafe_allow_html=True,
)

attendance_dir = Path("Attendance")
attendance_dir.mkdir(parents=True, exist_ok=True)

ts = time.time()
date = datetime.fromtimestamp(ts).strftime('%d-%m-%y')
attendance_file = attendance_dir / f'Attendance_{date}.csv'

try:
    df = pd.read_csv(attendance_file)
    file_status = "loaded"
except FileNotFoundError:
    df = pd.DataFrame(columns=["NAME", "DATE", "TIME"])
    file_status = "missing"

from streamlit_autorefresh import st_autorefresh
count = st_autorefresh(interval=2000, limit=100, key="attendance-refresher")

with st.container():
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        st.markdown("""
            <div class='section-card'>
                <div class='header-divider'></div>
                <h3 style='margin:0; color:#1f3d5a;'>Live Attendance Monitor</h3>
                <p style='color:#5b6c86; margin-top:0.5rem; line-height:1.6;'>This dashboard refreshes automatically to display today’s most recent attendance entries with clear date and time stamps.</p>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-title'>Attendance Records</div>
                <div class='metric-value'>{len(df)}</div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-title'>Last Updated</div>
                <div class='metric-value'>{datetime.now().strftime('%H:%M:%S')}</div>
            </div>
        """, unsafe_allow_html=True)

if file_status == "missing":
    st.warning(
        f"Attendance file for today was not found: {attendance_file.name}.\nStart the face-recognition attendance process first to generate data."
    )

st.markdown("---")

if len(df) == 0:
    st.info("No attendance records are available yet for today.")
else:
    display_df = df.reset_index(drop=True)
    display_df.index = display_df.index + 1
    display_df.index.name = "S.No"
    st.markdown(
        """
        <div class='table-card'>
            <div class='attendance-header'>Today’s Attendance Records</div>
            <div class='attendance-subtitle'>Latest detected faces are logged automatically into the attendance file.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.dataframe(display_df, use_container_width=True)

st.markdown(
    """
    <div class='note-box'>
        <strong>Note:</strong> The system uses a local attendance CSV file under the Attendance folder and refreshes every 2 seconds.
    </div>
    """,
    unsafe_allow_html=True,
)
