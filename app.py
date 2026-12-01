import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Karnataka Public Development Portal",
    page_icon="🏛️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "MPLADS_Dashboard_Data.csv"

# =====================================================
# DESIGN
# =====================================================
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
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #e5eaf1;
}
[data-testid="stSidebar"] {
    background-color: #10243a;
}
[data-testid="stSidebar"] * {
    color: white;
}
h1, h2, h3 {
    color: #17365d;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        st.error(
            "Dataset not found. Make sure "
            "MPLADS_Dashboard_Data.csv is in the same "
            "GitHub folder as app.py."
        )
        st.stop()

    data = pd.read_csv(DATA_PATH)

    required_columns = [
        "WORK_RECOMMENDATION_DTL_ID",
        "WORK_DESCRIPTION",
        "CONSTITUENCY",
        "MP_NAME",
        "RECOMMENDED_AMOUNT",
        "IS_RECOMMENDED",
        "SANCTION_AMOUNT",
        "IS_SANCTIONED",
        "ACTUAL_AMOUNT",
        "IS_COMPLETED",
        "ANOMALY_STATUS",
        "ANOMALY_V2",
        "REVIEW_REASON"
    ]

    missing = [c for c in required_columns if c not in data.columns]

    if missing:
        st.error(f"Missing dataset columns: {missing}")
        st.stop()

    for col in ["IS_RECOMMENDED", "IS_SANCTIONED", "IS_COMPLETED"]:
        data[col] = (
            data[col].astype(str).str.strip().str.lower()
            .map({"true": True, "false": False})
            .fillna(False)
        )

    for col in [
        "RECOMMENDED_AMOUNT",
        "SANCTION_AMOUNT",
        "ACTUAL_AMOUNT",
        "AVERAGE_RATING"
    ]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    return data

df = load_data()

# =====================================================
# SIDEBAR
# =====================================================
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
st.sidebar.caption("AI flags indicate unusual patterns, not proof of wrongdoing.")

# =====================================================
# COMMON DATA
# =====================================================
recommended = df[df["IS_RECOMMENDED"] == True]
sanctioned = df[df["IS_SANCTIONED"] == True]
completed = df[df["IS_COMPLETED"] == True]

recommended_amount = recommended["RECOMMENDED_AMOUNT"].sum() / 10000000
sanctioned_amount = sanctioned["SANCTION_AMOUNT"].sum() / 10000000
actual_amount = completed["ACTUAL_AMOUNT"].sum() / 10000000

# =====================================================
# 1. OVERVIEW
# =====================================================
if page == "Overview":

    st.title("Karnataka Public Development Portal")
    st.caption("MPLADS AI Monitor | Project, financial and development overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Projects", f"{len(df):,}")
    c2.metric("Constituencies", f"{df['CONSTITUENCY'].nunique()}")
    c3.metric("Sanctioned Projects", f"{len(sanctioned):,}")
    c4.metric("Completed Projects", f"{len(completed):,}")

    st.divider()
    st.subheader("Financial Overview")

    f1, f2, f3 = st.columns(3)
    f1.metric("Recommended Amount", f"₹{recommended_amount:.2f} Cr")
    f2.metric("Sanctioned Amount", f"₹{sanctioned_amount:.2f} Cr")
    f3.metric("Actual Expenditure", f"₹{actual_amount:.2f} Cr")

    st.divider()
    st.subheader("Project Progress")

    status_data = pd.DataFrame({
        "Stage": ["Recommended", "Sanctioned", "Completed"],
        "Projects": [len(recommended), len(sanctioned), len(completed)]
    })

    constituency_data = (
        df["CONSTITUENCY"].value_counts().head(10)
        .rename_axis("Constituency")
        .reset_index(name="Projects")
    )

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            status_data,
            x="Stage",
            y="Projects",
            color="Stage",
            text="Projects",
            title="Projects by Development Stage"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.bar(
            constituency_data,
            x="Projects",
            y="Constituency",
            orientation="h",
            text="Projects",
            title="Top 10 Constituencies"
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("AI Investigation Snapshot")

    anomaly_count = int((df["ANOMALY_STATUS"] == "Anomaly").sum())
    normal_count = int((df["ANOMALY_STATUS"] == "Normal").sum())
    review_count = int(df["REVIEW_REASON"].notna().sum())

    a1, a2, a3 = st.columns(3)
    a1.metric("AI Anomaly Flags", anomaly_count)
    a2.metric("AI Normal Predictions", normal_count)
    a3.metric("Manual Review Cases", review_count)

    st.info(
        "AI flags highlight unusual financial patterns for human review. "
        "They do not establish fraud or misconduct."
    )

# =====================================================
# 2. PROJECT EXPLORER
# =====================================================
elif page == "Project Explorer":

    st.title("Project Explorer")
    st.caption("Search and filter Karnataka MPLADS projects")

    search_text = st.text_input(
        "Search project description, ID or MP name"
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        choices = ["All"] + sorted(
            df["CONSTITUENCY"].dropna().unique().tolist()
        )
        constituency = st.selectbox("Constituency", choices)

    with c2:
        stage = st.selectbox(
            "Project Stage",
            ["All", "Recommended", "Sanctioned", "Completed"]
        )

    with c3:
        ai_filter = st.selectbox(
            "AI Review Status",
            ["All", "Anomaly", "Normal", "Manual Review Cases"]
        )

    filtered = df.copy()

    if search_text:
        mask = pd.Series(False, index=filtered.index)
        for col in [
            "WORK_DESCRIPTION",
            "WORK_RECOMMENDATION_DTL_ID",
            "MP_NAME"
        ]:
            mask |= filtered[col].astype(str).str.contains(
                search_text, case=False, na=False
            )
        filtered = filtered[mask]

    if constituency != "All":
        filtered = filtered[filtered["CONSTITUENCY"] == constituency]

    if stage == "Recommended":
        filtered = filtered[filtered["IS_RECOMMENDED"]]
    elif stage == "Sanctioned":
        filtered = filtered[filtered["IS_SANCTIONED"]]
    elif stage == "Completed":
        filtered = filtered[filtered["IS_COMPLETED"]]

    if ai_filter == "Anomaly":
        filtered = filtered[filtered["ANOMALY_STATUS"] == "Anomaly"]
    elif ai_filter == "Normal":
        filtered = filtered[filtered["ANOMALY_STATUS"] == "Normal"]
    elif ai_filter == "Manual Review Cases":
        filtered = filtered[filtered["REVIEW_REASON"].notna()]

    st.metric("Matching Projects", f"{len(filtered):,}")

    columns = [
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
        filtered[columns],
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Filtered Projects CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        "MPLADS_Filtered_Projects.csv",
        "text/csv"
    )

# =====================================================
# 3. FINANCIAL INTELLIGENCE
# =====================================================
elif page == "Financial Intelligence":

    st.title("Financial Intelligence")
    st.caption("Stage-wise project funding and expenditure analysis")

    c1, c2, c3 = st.columns(3)
    c1.metric("Recommended", f"₹{recommended_amount:.2f} Cr")
    c2.metric("Sanctioned", f"₹{sanctioned_amount:.2f} Cr")
    c3.metric("Actual Expenditure", f"₹{actual_amount:.2f} Cr")

    st.divider()

    financial = pd.DataFrame({
        "Financial Stage": [
            "Recommended",
            "Sanctioned",
            "Actual Expenditure"
        ],
        "Amount (₹ Crore)": [
            recommended_amount,
            sanctioned_amount,
            actual_amount
        ]
    })

    fig = px.bar(
        financial,
        x="Financial Stage",
        y="Amount (₹ Crore)",
        color="Financial Stage",
        text_auto=".2f",
        title="Stage-wise Financial Summary"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Completed Project Expenditure")

    if not completed.empty:
        completed_finance = completed[
            ["CONSTITUENCY", "SANCTION_AMOUNT", "ACTUAL_AMOUNT"]
        ].copy()

        completed_finance["Difference"] = (
            completed_finance["SANCTION_AMOUNT"]
            - completed_finance["ACTUAL_AMOUNT"]
        )

        st.dataframe(
            completed_finance,
            use_container_width=True,
            hide_index=True
        )

# =====================================================
# 4. AI INVESTIGATION
# =====================================================
elif page == "AI Investigation":

    st.title("AI Anomaly Investigation")
    st.caption("Identify unusual expenditure patterns for manual review")

    anomaly = df[df["ANOMALY_STATUS"] == "Anomaly"].copy()
    normal = df[df["ANOMALY_STATUS"] == "Normal"].copy()
    review = df[df["REVIEW_REASON"].notna()].copy()

    c1, c2, c3 = st.columns(3)
    c1.metric("Anomaly Predictions", len(anomaly))
    c2.metric("Normal Predictions", len(normal))
    c3.metric("Common Review Cases", len(review))

    st.info(
        "An anomaly is a statistical signal, not proof of fraud. "
        "Verify source records before drawing conclusions."
    )

    st.subheader("Model Comparison")

    if "ANOMALY_V2" in df.columns:
        comparison = df[
            df["ANOMALY_STATUS"].notna() & df["ANOMALY_V2"].notna()
        ]

        if not comparison.empty:
            agreement = (
                comparison["ANOMALY_STATUS"] == comparison["ANOMALY_V2"]
            ).mean() * 100

            st.metric("Agreement between two models", f"{agreement:.2f}%")

    st.subheader("Projects Flagged for Review")

    if not review.empty:
        show_cols = [
            "WORK_RECOMMENDATION_DTL_ID",
            "WORK_DESCRIPTION",
            "CONSTITUENCY",
            "MP_NAME",
            "SANCTION_AMOUNT",
            "ACTUAL_AMOUNT",
            "ANOMALY_STATUS",
            "REVIEW_REASON"
        ]

        st.dataframe(
            review[show_cols],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.write("No common review cases found.")

# =====================================================
# 5. KARNATAKA INSIGHTS
# =====================================================
elif page == "Karnataka Insights":

    st.title("Karnataka Development Insights")
    st.caption("Constituency-level project distribution")

    constituency_summary = (
        df.groupby("CONSTITUENCY", dropna=True)
        .agg(
            Total_Projects=("WORK_RECOMMENDATION_DTL_ID", "count"),
            Recommended=("IS_RECOMMENDED", "sum"),
            Sanctioned=("IS_SANCTIONED", "sum"),
            Completed=("IS_COMPLETED", "sum")
        )
        .reset_index()
    )

    constituency_summary["Completion Share (%)"] = (
        constituency_summary["Completed"]
        / constituency_summary["Sanctioned"].replace(0, pd.NA)
        * 100
    )

    fig = px.bar(
        constituency_summary.sort_values("Total_Projects", ascending=False),
        x="CONSTITUENCY",
        y="Total_Projects",
        title="Project Records by Constituency",
        hover_data=[
            "Recommended",
            "Sanctioned",
            "Completed",
            "Completion Share (%)"
        ]
    )

    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Constituency Summary")
    st.dataframe(
        constituency_summary.sort_values(
            "Total_Projects", ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Completion share is completed project records divided by sanctioned "
        "project records; it is not an on-time completion rate. "
        "A verified constituency boundary map is not included in this version."
    )

# =====================================================
# 6. REPORTS CENTRE
# =====================================================
elif page == "Reports Centre":

    st.title("Reports Centre")
    st.caption("Download project and financial reports")

    st.subheader("Full Project Dataset")

    st.download_button(
        "Download All Project Records",
        df.to_csv(index=False).encode("utf-8"),
        "MPLADS_All_Projects.csv",
        "text/csv"
    )

    st.divider()

    st.subheader("Constituency Report")

    report = (
        df.groupby("CONSTITUENCY", dropna=True)
        .agg(
            Total_Projects=("WORK_RECOMMENDATION_DTL_ID", "count"),
            Recommended=("IS_RECOMMENDED", "sum"),
            Sanctioned=("IS_SANCTIONED", "sum"),
            Completed=("IS_COMPLETED", "sum")
        )
        .reset_index()
    )

    st.download_button(
        "Download Constituency Summary",
        report.to_csv(index=False).encode("utf-8"),
        "MPLADS_Constituency_Summary.csv",
        "text/csv"
    )

    st.divider()

    st.subheader("AI Review Report")

    review_report = df[df["REVIEW_REASON"].notna()]

    st.download_button(
        "Download AI Review Cases",
        review_report.to_csv(index=False).encode("utf-8"),
        "MPLADS_AI_Review_Cases.csv",
        "text/csv"
    )

    st.caption(
        "Reports contain the available dataset records and model review "
        "signals. AI flags are not findings of wrongdoing."
    )

# =====================================================
# FOOTER
# =====================================================
st.divider()
st.caption(
    "Karnataka Public Development Portal | MPLADS AI Monitor | "
    "Data-driven public project monitoring"
)
