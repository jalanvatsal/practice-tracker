import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from pathlib import Path
from practice_tracker.database import get_sessions
from practice_tracker.analytics import get_practice_time_by_focus

# Page configuration
st.set_page_config(
    page_title="Practice Tracker",
    page_icon=Path("/Users/vatsaljalan/Desktop/mad pics/offbeat_favicon_pack/favicon.ico"),
    layout="wide"
)


# Subtle styling
st.markdown("""
<style>
    .stApp {
        background-color: #14250d;
    }

    .block-container {
        max-width: 1100px;
        padding-top: 3rem;
    }

    h1 {
        color: #E5EDE5;
        letter-spacing: -1px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #29382B;
        border-radius: 8px;
    }

    hr {
        border-color: #29382B;
    }
</style>
""", unsafe_allow_html=True)


# Dashboard header
st.title("Neo's Lab")
st.caption("Practice Logging Utility")

st.divider()

sessions = get_sessions()
if not sessions:
    st.write("No practice sessions have been logged yet.")
else:
    df = pd.DataFrame(sessions, columns=["ID", "Date", "Minutes", "Focus"])
    display_df = df[["Date", "Minutes", "Focus"]].copy()
    display_df["Date"] = pd.to_datetime(display_df["Date"]).dt.strftime("%b %d, %Y · %-I:%M %p")

    st.subheader("History")
    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Practice Distribution")

    focus_data = get_practice_time_by_focus()
    focuses = list(focus_data.keys())
    minutes = list(focus_data.values())

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=minutes,
        theta=focuses,
    ))
    st.plotly_chart(fig, use_container_width=True)
