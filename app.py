
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Karnataka Public Development Portal",
    page_icon="🏛️",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}
.block-container {
    padding-top: 1.5rem;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5eaf1;
}
[data-testid="stSidebar"] {
    background-color: #10243a;
}
[data-testid="stSidebar"] * {
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
DATA_PATH = "/content/MPLADS_Dashboard_Data.csv"

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH)

    for col in ["IS_RECOMMENDED", "IS_SANCTIONED", "IS_COMPLETED"]:
        data[col] = data[col].astype(str).str.lower().map(
            {"true": True, "false": False}
        )

    return data

df = load_data()

# ---------------- SIDEBAR ----------------
st.sidebar.title("🏛️ Karnataka Portal")
st.sidebar.caption("MPLADS AI Monitor")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Project Explorer",
        "Financial Intelligence",
        "AI Investigation",
        "Karnataka Insights",
        "Reports Centre"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Data source: MPLADS project dataset")
st.sidebar.caption("AI flags are for review, not proof of wrongdoing.")

# ---------------- OVERVIEW ----------------
if page == "Overview":

    st.title("Karnataka Public Development Portal")
    st.caption("MPLADS AI Monitor | Project, financial and development overview")

    # Financial totals calculated using project stage
    recommended = df[df["IS_RECOMMENDED"] == True]
    sanctioned = df[df["IS_SANCTIONED"] == True]
    completed = df[df["IS_COMPLETED"] == True]

    total_projects = len(df)
    total_constituencies = df["CONSTITUENCY"].nunique()

    recommended_amount = recommended["RECOMMENDED_AMOUNT"].sum() / 10000000
    sanctioned_amount = sanctioned["SANCTION_AMOUNT"].sum() / 10000000
    actual_amount = completed["ACTUAL_AMOUNT"].sum() / 10000000

    st.subheader("Development at a glance")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Projects", f"{total_projects:,}")
    c2.metric("Constituencies", f"{total_constituencies}")
    c3.metric("Sanctioned Projects", f"{len(sanctioned):,}")
    c4.metric("Completed Projects", f"{len(completed):,}")

    st.divider()

    st.subheader("Financial Overview")

    f1, f2, f3 = st.columns(3)
    f1.metric("Recommended Amount", f"₹{recommended_amount:.2f} Cr")
    f2.metric("Sanctioned Amount", f"₹{sanctioned_amount:.2f} Cr")
    f3.metric("Actual Expenditure", f"₹{actual_amount:.2f} Cr")

    st.divider()

    # Project status chart
    st.subheader("Project Progress")

    status_data = pd.DataFrame({
        "Project Stage": ["Recommended", "Sanctioned", "Completed"],
        "Projects": [
            len(recommended),
            len(sanctioned),
            len(completed)
        ]
    })

    # Constituency chart
    constituency_data = (
        df["CONSTITUENCY"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    constituency_data.columns = ["Constituency", "Projects"]

    left, right = st.columns(2)

    with left:
        fig_status = px.bar(
            status_data,
            x="Project Stage",
            y="Projects",
            color="Project Stage",
            title="Projects by Development Stage",
            text="Projects"
        )
        fig_status.update_layout(
            showlegend=False,
            plot_bgcolor="white",
            paper_bgcolor="white"
        )
        st.plotly_chart(fig_status, use_container_width=True)

    with right:
        fig_const = px.bar(
            constituency_data,
            x="Projects",
            y="Constituency",
            orientation="h",
            title="Top 10 Constituencies by Project Records",
            text="Projects"
        )
        fig_const.update_layout(
            yaxis={"categoryorder": "total ascending"},
            plot_bgcolor="white",
            paper_bgcolor="white"
        )
        st.plotly_chart(fig_const, use_container_width=True)

    st.divider()

    # AI overview
    st.subheader("AI Investigation Snapshot")

    anomaly_count = (df["ANOMALY_STATUS"] == "Anomaly").sum()
    normal_count = (df["ANOMALY_STATUS"] == "Normal").sum()
    review_count = df["REVIEW_REASON"].notna().sum()

    a1, a2, a3 = st.columns(3)
    a1.metric("AI Anomaly Flags", int(anomaly_count))
    a2.metric("AI Normal Predictions", int(normal_count))
    a3.metric("Common Review Cases", int(review_count))

    st.info(
        "AI anomaly flags identify unusual financial patterns for further "
        "investigation. They do not establish fraud or misconduct."
    )

elif page == "Project Explorer":

    st.title("Project Explorer")
    st.caption("Search, filter and investigate Karnataka MPLADS projects")

    # Search
    search_text = st.text_input(
        "Search by project description, ID or MP name",
        placeholder="Enter a keyword..."
    )

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        constituencies = ["All"] + sorted(
            df["CONSTITUENCY"].dropna().unique().tolist()
        )
        selected_constituency = st.selectbox(
            "Constituency", constituencies
        )

    with col2:
        stage = st.selectbox(
            "Project Stage",
            ["All", "Recommended", "Sanctioned", "Completed"]
        )

    with col3:
        anomaly_filter = st.selectbox(
            "AI Review Status",
            ["All", "Anomaly", "Normal", "Manual Review Cases"]
        )

    filtered = df.copy()

    if search_text:
        search_columns = [
            "WORK_DESCRIPTION",
            "WORK_RECOMMENDATION_DTL_ID",
            "MP_NAME"
        ]
        mask = pd.Series(False, index=filtered.index)

        for col in search_columns:
            mask |= filtered[col].astype(str).str.contains(
                search_text, case=False, na=False
            )

        filtered = filtered[mask]

    if selected_constituency != "All":
        filtered = filtered[
            filtered["CONSTITUENCY"] == selected_constituency
        ]

    if stage == "Recommended":
        filtered = filtered[filtered["IS_RECOMMENDED"] == True]
    elif stage == "Sanctioned":
        filtered = filtered[filtered["IS_SANCTIONED"] == True]
    elif stage == "Completed":
        filtered = filtered[filtered["IS_COMPLETED"] == True]

    if anomaly_filter == "Anomaly":
        filtered = filtered[filtered["ANOMALY_STATUS"] == "Anomaly"]
    elif anomaly_filter == "Normal":
        filtered = filtered[filtered["ANOMALY_STATUS"] == "Normal"]
    elif anomaly_filter == "Manual Review Cases":
        filtered = filtered[filtered["REVIEW_REASON"].notna()]

    st.divider()

    st.subheader("Search Results")

    m1, m2 = st.columns(2)
    m1.metric("Matching Projects", f"{len(filtered):,}")
    m2.metric("Constituencies in Results",
              filtered["CONSTITUENCY"].nunique())

    display_columns = [
        "WORK_RECOMMENDATION_DTL_ID",
        "WORK_DESCRIPTION",
        "CONSTITUENCY",
        "MP_NAME",
        "RECOMMENDED_AMOUNT",
        "SANCTION_AMOUNT",
        "ACTUAL_AMOUNT",
        "ANOMALY_STATUS",
        "REVIEW_REASON"
    ]

    st.dataframe(
        filtered[display_columns],
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Projects (CSV)",
        data=csv_data,
        file_name="MPLADS_Filtered_Projects.csv",
        mime="text/csv"
    )

else:
    st.title(page)
    st.info("This module will be developed in the next stages.")
