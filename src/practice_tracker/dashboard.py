import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from pathlib import Path
from practice_tracker.database import get_sessions
from practice_tracker.analytics import (
    get_practice_time_by_focus, 
    get_weekly_practice_time, 
    get_lifetime_practice_time, 
    get_total_sessions,
    get_average_session_duration,
    get_current_streak,
)

MIN_WEEKLY_PRACTICE_TIME = 420 # minutes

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
        background:
            radial-gradient(
                ellipse at 15% 15%,
                rgba(49, 79, 117, 0.25),
                transparent 48%
            ),
            radial-gradient(
                ellipse at 85% 75%,
                rgba(38, 91, 91, 0.18),
                transparent 45%
            ),
            radial-gradient(
                ellipse at 50% 100%,
                rgba(48, 42, 91, 0.16),
                transparent 50%
            ),
            #080C17;
        background-attachment: fixed;
    }

    .block-container {
        max-width: 1100px;
        padding-top: 3rem;
        position: relative;
        z-index: 1;
    }

    h1 {
        color: #E5EAF4;
        letter-spacing: -1px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid rgba(147, 170, 195, 0.16);
        border-radius: 10px;
    }

    hr {
        border-color: rgba(147, 170, 195, 0.18);
    }

    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 0;
        background-image:
            radial-gradient(1px 1px at 8% 18%, rgba(220,230,255,0.8) 50%, transparent 100%),
            radial-gradient(1px 1px at 22% 62%, rgba(180,210,230,0.6) 50%, transparent 100%),
            radial-gradient(2px 2px at 38% 28%, rgba(220,230,255,0.5) 50%, transparent 100%),
            radial-gradient(1px 1px at 55% 82%, rgba(220,230,255,0.6) 50%, transparent 100%),
            radial-gradient(1px 1px at 73% 16%, rgba(180,210,230,0.7) 50%, transparent 100%),
            radial-gradient(2px 2px at 89% 55%, rgba(220,230,255,0.5) 50%, transparent 100%);
        opacity: 0.7;
    }
            
    @keyframes reveal {
        from {
            opacity: 0;
            transform: translateY(12px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .st-key-lab_header,
    .st-key-lab_metrics,
    .st-key-lab_entries,
    .st-key-radar_chart,
    .st-key-activity_heatmap,
    .st-key-weekly_goal {
        animation: reveal 1.8s ease-out both;
    }

    .st-key-lab_header {
        animation-delay: 0.05s;
    }

    .st-key-lab_metrics {
        animation-delay: 0.20s;
    }

    .st-key-lab_entries {
        animation-delay: 0.50s;
    }
            
    .st-key-radar_chart {
        animation: reveal 2s ease-out both;
        animation-delay: 1.00s;
    }

    .st-key-activity_heatmap {
        animation: reveal 2s ease-out both;
        animation-delay: 1.30s;
    }
            
    .st-key-weekly_goal {
        animation-delay: 1.70s;
    }
</style>
""", unsafe_allow_html=True)


# Dashboard header
with st.container(key="lab_header"):
    st.markdown("""
        <h1 style="
            color: #E5EAF4;
            margin-bottom: 0;
        ">
            Neo's Lab
        </h1>
        <p style="
            color: #91A4B9;
            margin-top: 4px;
            margin-bottom: 0;
        ">
            Practice Logging Utility
        </p>
    """, unsafe_allow_html=True)

# Lifetime metrics
lifetime_hours = get_lifetime_practice_time()
total_sessions = get_total_sessions()
average_session_duration = get_average_session_duration()

with st.container(key="lab_metrics"):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="reveal reveal-card-1" style="
                background: rgba(101, 185, 170, 0.045);
                border: 1px solid rgba(147, 170, 195, 0.14);
                border-radius: 12px;
                padding: 22px 26px;
            ">
                <div style="
                    color: #91A4B9;
                    font-size: 11px;
                    letter-spacing: 1.8px;
                    font-weight: 600;
                ">
                    LIFETIME LAB HOURS
                </div>
                <div style="
                    color: #E5EAF4;
                    font-size: 38px;
                    font-weight: 600;
                    letter-spacing: -1.5px;
                    margin-top: 8px;
                ">
                    {lifetime_hours}
                    <span style="
                        color: #65B9AA;
                        font-size: 18px;
                        font-weight: 500;
                        letter-spacing: 0;
                    ">hours</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="reveal reveal-card-2" style="
                background: rgba(101, 185, 170, 0.045);
                border: 1px solid rgba(147, 170, 195, 0.14);
                border-radius: 12px;
                padding: 22px 26px;
            ">
                <div style="
                    color: #91A4B9;
                    font-size: 11px;
                    letter-spacing: 1.8px;
                    font-weight: 600;
                ">
                    TOTAL LAB SESSIONS
                </div>
                <div style="
                    color: #E5EAF4;
                    font-size: 38px;
                    font-weight: 600;
                    letter-spacing: -1.5px;
                    margin-top: 8px;
                ">
                    {total_sessions}
                    <span style="
                        color: #65B9AA;
                        font-size: 18px;
                        font-weight: 500;
                        letter-spacing: 0;
                    ">sessions</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="reveal reveal-card-3" style="
                background: rgba(101, 185, 170, 0.045);
                border: 1px solid rgba(147, 170, 195, 0.14);
                border-radius: 12px;
                padding: 22px 26px;
            ">
                <div style="
                    color: #91A4B9;
                    font-size: 11px;
                    letter-spacing: 1.8px;
                    font-weight: 600;
                ">
                    AVG. LAB DURATION
                </div>
                <div style="
                    color: #E5EAF4;
                    font-size: 38px;
                    font-weight: 600;
                    letter-spacing: -1.5px;
                    margin-top: 8px;
                ">
                    {average_session_duration}
                    <span style="
                        color: #65B9AA;
                        font-size: 18px;
                        font-weight: 500;
                        letter-spacing: 0;
                    ">min</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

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

    with st.container(key="lab_entries"):
        st.subheader("Lab Entries")
        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True,
        )

    # Practice Distribution Chart
    with st.container(key="radar_chart"):
        st.subheader("Practice Distribution")

        focus_data = get_practice_time_by_focus()
        focuses = list(focus_data.keys())
        minutes = list(focus_data.values())

        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=minutes,
            theta=focuses,
            fill='toself',
            fillcolor="rgba(101, 185, 170, 0.22)",
            line=dict(
                color="#65B9AA",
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
    with st.container(key="activity_heatmap"):
        st.subheader("Activity Heatmap")

        col1, col2 = st.columns([3, 1])
        col1.caption("Your recent consistency")

        current_streak = get_current_streak()
        with col2:
            st.markdown(
                f"""
                <div style="
                    display: flex;
                    align-items: center;
                    justify-content: flex-end;
                    gap: 6px;
                    padding-top: 8px;
                    white-space: nowrap;
                ">
                    <span style="font-size: 16px;">⛯</span>
                    <span style="
                        color: #65B9AA;
                        font-size: 13px;
                        font-weight: 600;
                    ">Current: {current_streak}-day streak!</span>
                </div>
                """,
                unsafe_allow_html=True
            )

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
                [0.0, "#172231"],
                [0.2, "#244052"],
                [0.5, "#397C83"],
                [1.0, "#8BD8C0"]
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

    # Weekly Goal Check
    with st.container(key="weekly_goal"):
        weekly_minutes = get_weekly_practice_time()
        if weekly_minutes < MIN_WEEKLY_PRACTICE_TIME:
            st.warning(
                f"Weekly Neo Upgrades Needed: {weekly_minutes}/{MIN_WEEKLY_PRACTICE_TIME} minutes achieved. "
                "Back to training!",
                icon="⚠️",
            )
        else:
            st.success(
                f"Weekly Neo Upgrades achieved! "
                f"{weekly_minutes}/{MIN_WEEKLY_PRACTICE_TIME} minutes."
            )
