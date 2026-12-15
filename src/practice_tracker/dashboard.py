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
    # Session History Table
    df = pd.DataFrame(sessions, columns=["ID", "Date", "Minutes", "Focus"])
    df["Date"] = pd.to_datetime(df["Date"])
    display_df = df[["Date", "Minutes", "Focus"]].copy()
    display_df["Date"] = pd.to_datetime(display_df["Date"]).dt.strftime("%b %d, %Y · %-I:%M %p")

    st.subheader("History")
    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
    )

    # Practice Distribution Chart
    st.subheader("Practice Distribution")

    focus_data = get_practice_time_by_focus()
    focuses = list(focus_data.keys())
    minutes = list(focus_data.values())

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=minutes,
        theta=focuses,
        fill='toself',
        fillcolor="rgba(140, 207, 145, 0.25)",
        line=dict(
            color="#8CCF91",
            width=2
        ),
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                gridcolor="#52647D"
            ),
            angularaxis=dict(
                gridcolor="#52647D"
            ),
            bgcolor="rgba(0,0,0,0)"
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E5EDE5"),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

    # Practice Intensity Heatmap
    st.subheader("Heatmap of Daily Practice")
    st.caption("Your daily practice over the last 30 days")

    today = pd.Timestamp.today().normalize()
    start_date = today - pd.Timedelta(days=29)

    # Aggregate total practice minutes per day
    daily_minutes = (
        df.assign(Date=df["Date"].dt.normalize())
        .groupby("Date")["Minutes"]
        .sum()
    )

    # Generate the 30-day date range
    dates = pd.date_range(start_date, today)

    # Arrange dates into calendar weeks (7 rows)
    grid_start = start_date - pd.Timedelta(days=start_date.dayofweek)
    num_weeks = ((today - grid_start).days // 7) + 1

    z = [[None for _ in range(num_weeks)] for _ in range(7)]
    hover_dates = [["" for _ in range(num_weeks)] for _ in range(7)]

    for date in dates:
        week = (date - grid_start).days // 7
        weekday = date.dayofweek

        z[weekday][week] = int(daily_minutes.get(date, 0))
        hover_dates[weekday][week] = date.strftime("%b %d, %Y")

    # Plot heatmap
    fig = go.Figure(go.Heatmap(
        z=z,
        x=list(range(num_weeks)),
        y=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        customdata=hover_dates,
        colorscale=[
            [0.0, "#1B2A1B"],
            [0.2, "#24532D"],
            [0.5, "#328F46"],
            [1.0, "#75E085"]
        ],
        zmin=0,
        zmax=max(int(daily_minutes.max()), 1),
        showscale=False,
        xgap=4,
        ygap=4,
        hoverongaps=False,
        hovertemplate="%{customdata}<br>%{z} minutes<extra></extra>"
    ))

    fig.update_layout(
        height=190,
        margin=dict(l=35, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E5EDE5"),
        xaxis=dict(
            showticklabels=False,
            showgrid=False,
            zeroline=False,
            ticks=""
        ),
        yaxis=dict(
            tickmode="array",
            tickvals=["Mon", "Wed", "Fri", "Sun"],
            ticktext=["Mon", "Wed", "Fri", "Sun"],
            autorange="reversed",
            showgrid=False,
            zeroline=False,
            ticks=""
        )
    )
    st.plotly_chart(fig, use_container_width=True)
