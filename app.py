import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CivicPulse | Ticket Analytics",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------
st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* KPI Cards */
div[data-testid="stMetric"] {
    background-color: #ffffff !important;
    border: 1px solid #dbe2ea;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

/* KPI Labels */
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] *,
div[data-testid="stMetricLabel"] p {
    color: #334155 !important;
    opacity: 1 !important;
    font-size: 15px !important;
    font-weight: 700 !important;
}

/* KPI Values */
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
    color: #172554 !important;
    opacity: 1 !important;
    font-size: 32px !important;
    font-weight: 700 !important;
}
/* Custom KPI Cards */
.kpi-card {
    background-color: #ffffff;
    border: 1px solid #dbe2ea;
    border-radius: 12px;
    padding: 20px;
    min-height: 105px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.kpi-label {
    color: #475569 !important;
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 12px;
}

.kpi-value {
    color: #172554 !important;
    font-size: 30px;
    font-weight: 750;
}

    /* KPI Delta */
    div[data-testid="stMetricDelta"] {
        color: #15803d !important;
    }

    h1 {
        color: #172554;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "dashboard_data"


@st.cache_data
def load_data():

    files = sorted(DATA_DIR.glob("TB_tickets_*.csv"))

    files = [
        file for file in files
        if file.name != "TB_tickets_targets.csv"
    ]

    if not files:
        raise FileNotFoundError("No monthly CSV files found.")

    frames = []

    for file in files:

        df = pd.read_csv(file, dtype=str)

        df["SOURCE_FILE"] = file.name

        frames.append(df)

    data = pd.concat(frames, ignore_index=True)

    # Remove duplicate ticket IDs if present
    data = data.drop_duplicates(
        subset=["TICKET_ID"],
        keep="first"
    )

    # Clean text columns
    for col in ["ISSUE", "AREA", "STATE", "VIA"]:
        data[col] = data[col].fillna("Unknown").str.strip()

    # Parse dates
    data["CREATED"] = pd.to_datetime(
        data["CREATED"],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    data["CLOSED"] = pd.to_datetime(
        data["CLOSED"],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    data = data.dropna(subset=["CREATED"])

    return data


try:
    df = load_data()

except Exception as e:
    st.error(f"Unable to load ticket data: {e}")
    st.stop()





# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_col1, header_col2 = st.columns([4, 1.5], vertical_alignment="center")

with header_col1:
    st.title("CivicPulse")
    st.subheader("Ticket Analytics Dashboard")

    st.caption(
        "Tarang Broadband | Customer Support Performance & Service Analytics"
    )

with header_col2:
    logo_path = PROJECT_DIR / "assets" / "logicveda_logo.png"

    if logo_path.exists():
        st.image(
            str(logo_path),
            width=210
        )

st.divider()

# --------------------------------------------------
# FILTERS
# --------------------------------------------------

st.subheader("Dashboard Filters")

col1, col2, col3 = st.columns(3)

min_date = df["CREATED"].min().date()
max_date = df["CREATED"].max().date()

with col1:

    date_range = st.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

with col2:

    categories = sorted(df["ISSUE"].unique())

    selected_category = st.selectbox(
        "Select Category",
        ["All Categories"] + categories
    )

with col3:

    areas = sorted(df["AREA"].unique())

    selected_area = st.selectbox(
        "Select Area",
        ["All Areas"] + areas
    )


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

if len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = df[
        (df["CREATED"].dt.date >= start_date) &
        (df["CREATED"].dt.date <= end_date)
    ].copy()

else:

    filtered_df = df.copy()


if selected_category != "All Categories":

    filtered_df = filtered_df[
        filtered_df["ISSUE"] == selected_category
    ]


if selected_area != "All Areas":

    filtered_df = filtered_df[
        filtered_df["AREA"] == selected_area
    ]


# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

total_tickets = filtered_df["TICKET_ID"].nunique()

closed_tickets = filtered_df["CLOSED"].notna().sum()

open_tickets = total_tickets - closed_tickets

closure_rate = (
    (closed_tickets / total_tickets) * 100
    if total_tickets > 0 else 0
)


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("Key Performance Indicators")

k1, k2, k3, k4 = st.columns(4)

kpi_data = [
    ("Total Tickets", f"{total_tickets:,}"),
    ("Closed Tickets", f"{closed_tickets:,}"),
    ("Open Tickets", f"{open_tickets:,}"),
    ("Closure Rate", f"{closure_rate:.1f}%")
]

columns = [k1, k2, k3, k4]

for col, (label, value) in zip(columns, kpi_data):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.divider()

# --------------------------------------------------
# DAILY TICKET TRENDS
# --------------------------------------------------

st.subheader("Daily Ticket Trends")

if not filtered_df.empty:

    daily_created = (
        filtered_df.groupby(
            filtered_df["CREATED"].dt.date
        )["TICKET_ID"]
        .nunique()
        .rename("Tickets Created")
    )

    daily_closed = (
        filtered_df.dropna(subset=["CLOSED"])
        .groupby(
            filtered_df.dropna(subset=["CLOSED"])["CLOSED"].dt.date
        )["TICKET_ID"]
        .nunique()
        .rename("Tickets Closed")
    )

    daily_trends = pd.concat(
        [daily_created, daily_closed],
        axis=1
    ).fillna(0).reset_index()

    daily_trends.columns = [
        "Date",
        "Tickets Created",
        "Tickets Closed"
    ]

    daily_trends = daily_trends.sort_values("Date")

    fig = px.line(
        daily_trends,
        x="Date",
        y=["Tickets Created", "Tickets Closed"],
        markers=True,
        title="Daily Ticket Creation and Closure Trends",
        labels={
            "value": "Number of Tickets",
            "Date": "Date",
            "variable": "Ticket Status"
        }
    )

    fig.update_layout(
        template="plotly_white",
        hovermode="x unified",
        legend_title="Ticket Status"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info("No ticket data available for the selected filters.")


st.divider()


# --------------------------------------------------
# RANKED TICKET ANALYSIS
# --------------------------------------------------

st.subheader("Ranked Ticket Analysis")

if not filtered_df.empty:

    ranked_df = (
        filtered_df.groupby(
            ["ISSUE", "AREA"]
        )
        .agg(
            Total_Tickets=("TICKET_ID", "nunique"),
            Closed_Tickets=("CLOSED", "count")
        )
        .reset_index()
    )

    ranked_df["Open_Tickets"] = (
        ranked_df["Total_Tickets"]
        - ranked_df["Closed_Tickets"]
    )

    ranked_df = ranked_df.sort_values(
        by="Total_Tickets",
        ascending=False
    ).reset_index(drop=True)

    ranked_df.insert(
        0,
        "Rank",
        range(1, len(ranked_df) + 1)
    )

    ranked_df.columns = [
        "Rank",
        "Category",
        "Area",
        "Total Tickets",
        "Closed Tickets",
        "Open Tickets"
    ]

    st.dataframe(
        ranked_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No ranked data available for the selected filters.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CivicPulse | Tarang Broadband Ticket Analytics | Data: November 2025 – October 2026"
)