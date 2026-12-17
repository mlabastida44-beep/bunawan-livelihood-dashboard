import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Bunawan Livelihood Dashboard",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load_data():
    return pd.read_csv("bunawan_livelihood_beneficiaries_2023_2026.csv")

df = load_data()

st.title("📊 Livelihood Program Beneficiary Monitoring & Participation Analysis")
st.caption("Municipality of Bunawan, Agusan del Sur")

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filter Data")
selected_brgy = st.sidebar.multiselect(
    "Barangay", options=sorted(df["barangay"].unique()), default=sorted(df["barangay"].unique())
)
selected_prog = st.sidebar.multiselect(
    "Program", options=sorted(df["program_name"].unique()), default=sorted(df["program_name"].unique())
)
selected_status = st.sidebar.multiselect(
    "Participation Status", options=sorted(df["participation_status"].unique()), default=sorted(df["participation_status"].unique())
)
selected_year = st.sidebar.multiselect(
    "Year", options=sorted(df["year"].unique()), default=sorted(df["year"].unique())
)

filtered_df = df[
    df["barangay"].isin(selected_brgy)
    & df["program_name"].isin(selected_prog)
    & df["participation_status"].isin(selected_status)
    & df["year"].isin(selected_year)
]

# --- KPI CARDS ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Beneficiaries", f"{len(filtered_df):,}")
col2.metric("Total Grants Disbursed", f"₱{filtered_df['grant_amount_php'].sum():,.0f}")
col3.metric("Avg Attendance Rate", f"{filtered_df['attendance_rate_pct'].mean():.1f}%" if len(filtered_df) else "0%")
col4.metric("Avg Monthly Income Gain", f"₱{filtered_df['income_change_php'].mean():,.0f}" if len(filtered_df) else "₱0")

st.divider()

# --- CHARTS ---
c1, c2 = st.columns(2)
with c1:
    brgy_counts = filtered_df["barangay"].value_counts().reset_index()
    brgy_counts.columns = ["Barangay", "Beneficiaries"]
    fig1 = px.bar(brgy_counts, x="Barangay", y="Beneficiaries", title="Beneficiaries by Barangay", color="Beneficiaries")
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    status_counts = filtered_df["participation_status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    fig2 = px.pie(status_counts, names="Status", values="Count", title="Participation Status Breakdown", hole=0.4)
    st.plotly_chart(fig2, use_container_width=True)

c3, c4 = st.columns(2)
with c3:
    prog_grants = filtered_df.groupby("program_name")["grant_amount_php"].sum().reset_index()
    fig3 = px.bar(prog_grants, x="grant_amount_php", y="program_name", orientation="h", title="Total Grants by Program (PHP)")
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    sector_inc = filtered_df.groupby("vulnerable_sector")["income_change_php"].mean().reset_index()
    fig4 = px.bar(sector_inc, x="vulnerable_sector", y="income_change_php", title="Avg Monthly Income Change by Vulnerable Sector (PHP)")
    st.plotly_chart(fig4, use_container_width=True)

# --- DATA TABLE ---
st.subheader("Beneficiary Records")
st.dataframe(filtered_df, use_container_width=True)