import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from PIL import Image
from datetime import datetime
import sqlite3
import io
import hashlib

st.set_page_config(
    page_title="Karnataka MPLADS AI Monitor",
    page_icon="🏛️",
    layout="wide"
)  

# =====================================================
# PREMIUM 3D GLASSMORPHISM DESIGN
# =====================================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background:
        radial-gradient(circle at 10% 10%, #12345a 0%, transparent 35%),
        radial-gradient(circle at 90% 80%, #123d4d 0%, transparent 35%),
        linear-gradient(135deg, #071426, #0b1930, #101f38);
    color: #eaf4ff;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

/* Headings */
h1, h2, h3 {
    color: #f0f8ff !important;
    font-weight: 750 !important;
    letter-spacing: 0.3px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #08182d,
        #102b48,
        #071426
    );
    border-right: 1px solid rgba(65, 190, 255, 0.25);
}

[data-testid="stSidebar"] * {
    color: #e5f4ff;
}

/* Sidebar navigation */
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(80,180,255,0.10);
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 7px;
    transition: all 0.25s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(0,190,255,0.15);
    transform: translateX(4px);
}

/* Glass KPI cards */
[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(30, 65, 100, 0.75),
        rgba(12, 30, 55, 0.85)
    );
    border: 1px solid rgba(80, 190, 255, 0.28);
    border-radius: 18px;
    padding: 22px 18px;
    box-shadow:
        0 12px 30px rgba(0,0,0,0.28),
        inset 0 1px 1px rgba(255,255,255,0.12);
    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-6px) scale(1.015);
    border-color: #28d9ff;
    box-shadow: 0 15px 35px rgba(0,190,255,0.18);
}

[data-testid="stMetricLabel"] {
    color: #9fc8e8 !important;
}

[data-testid="stMetricValue"] {
    color: #42dcff !important;
    font-weight: 800 !important;
}

/* Charts and content containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(18, 42, 70, 0.48);
    border: 1px solid rgba(80,180,255,0.18);
    border-radius: 18px;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(110deg, #087fc5, #05b9d5);
    color: white !important;
    border: 1px solid rgba(100,220,255,0.5);
    border-radius: 11px;
    font-weight: 700;
    transition: all 0.25s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 22px rgba(0,190,255,0.3);
}

/* Input fields */
.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    background: rgba(15, 38, 65, 0.85);
    color: white;
    border-radius: 10px;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(70,180,255,0.25);
    border-radius: 14px;
    overflow: hidden;
}

/* Dividers */
hr {
    border-color: rgba(80,180,255,0.22);
}

/* Smooth page appearance */
.main .block-container {
    animation: appear 0.65s ease-out;
}

@keyframes appear {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Mobile layout */
@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

</style>
""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "mplads_feedback.db"

# =====================================================
# DESIGN
# =====================================================
st.markdown("""
<style>
.stApp { background-color: #f4f7fb; }
.block-container { padding-top: 1.5rem; }
[data-testid="stMetric"] {
    background: white;
    padding: 14px;
    border-radius: 12px;
    border: 1px solid #e5eaf1;
}
[data-testid="stSidebar"] { background-color: #10243a; }
[data-testid="stSidebar"] * { color: white; }
h1, h2, h3 { color: #17365d; }
</style>
""", unsafe_allow_html=True)

# =====================================================
# DATA LOADING
# =====================================================
def clean_bool(series):
    return (
        series.astype(str).str.strip().str.lower()
        .map({
            "true": True, "1": True, "yes": True, "y": True,
            "false": False, "0": False, "no": False, "n": False
        })
        .fillna(False)
    )

def first_existing(columns, candidates):
    for name in candidates:
        if name in columns:
            return name
    return None

@st.cache_data
def load_data():
    combined = BASE_DIR / "MPLADS_Dashboard_Data.csv"

    recommended_file = BASE_DIR / "mplads_recommended.csv"
    sanctioned_file = BASE_DIR / "mplads_sanctioned.csv"
    completed_file = BASE_DIR / "mplads_completed.csv"

    if combined.exists():
        data = pd.read_csv(combined, low_memory=False)

    elif all(p.exists() for p in [
        recommended_file, sanctioned_file, completed_file
    ]):
        rec = pd.read_csv(recommended_file, low_memory=False)
        san = pd.read_csv(sanctioned_file, low_memory=False)
        com = pd.read_csv(completed_file, low_memory=False)

        key = "WORK_RECOMMENDATION_DTL_ID"

        if key not in rec.columns or key not in san.columns or key not in com.columns:
            raise ValueError(
                "All three CSV files must contain WORK_RECOMMENDATION_DTL_ID."
            )

        # Remove duplicate records for safe merging.
        rec = rec.drop_duplicates(subset=[key], keep="last")
        san = san.drop_duplicates(subset=[key], keep="last")
        com = com.drop_duplicates(subset=[key], keep="last")

        data = rec.merge(san, on=key, how="outer", suffixes=("", "_SAN"))
        data = data.merge(com, on=key, how="outer", suffixes=("", "_COM"))

        # Restore values from suffixed columns where original is empty.
        for col in list(data.columns):
            if col.endswith("_SAN") or col.endswith("_COM"):
                base = col.rsplit("_", 1)[0]
                if base in data.columns:
                    data[base] = data[base].combine_first(data[col])
                else:
                    data[base] = data[col]
                data.drop(columns=[col], inplace=True)

    else:
        raise FileNotFoundError(
            "No dataset found. Upload MPLADS_Dashboard_Data.csv OR all three "
            "files: mplads_recommended.csv, mplads_sanctioned.csv, "
            "mplads_completed.csv."
        )

    data.columns = [str(c).strip() for c in data.columns]

    # Add optional columns if absent.
    defaults = {
        "WORK_RECOMMENDATION_DTL_ID": "",
        "WORK_DESCRIPTION": "",
        "CONSTITUENCY": "Unknown",
        "MP_NAME": "Unknown",
        "RECOMMENDED_AMOUNT": 0,
        "SANCTION_AMOUNT": 0,
        "ACTUAL_AMOUNT": 0,
        "IS_RECOMMENDED": False,
        "IS_SANCTIONED": False,
        "IS_COMPLETED": False,
        "ANOMALY_STATUS": "Not assessed",
        "ANOMALY_V2": "Not assessed",
        "REVIEW_REASON": ""
    }

    for col, default in defaults.items():
        if col not in data.columns:
            data[col] = default

    for col in ["IS_RECOMMENDED", "IS_SANCTIONED", "IS_COMPLETED"]:
        data[col] = clean_bool(data[col])

    for col in [
        "RECOMMENDED_AMOUNT", "SANCTION_AMOUNT", "ACTUAL_AMOUNT",
        "AVERAGE_RATING", "LATITUDE", "LONGITUDE"
    ]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    for col in ["WORK_DESCRIPTION", "CONSTITUENCY", "MP_NAME",
                "ANOMALY_STATUS", "ANOMALY_V2", "REVIEW_REASON"]:
        data[col] = data[col].fillna("").astype(str)

    return data

try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load project data: {e}")
    st.info(
        "Check that the CSV files are in the same GitHub folder as app.py "
        "and that their names are correct."
    )
    st.stop()

# =====================================================
# COMMON HELPERS
# =====================================================
def money_crore(value):
    return f"₹{float(value or 0) / 10000000:,.2f} Cr"

def safe_sum(frame, col):
    if col not in frame.columns:
        return 0.0
    return pd.to_numeric(frame[col], errors="coerce").fillna(0).sum()

def safe_table(frame, columns=None):
    if columns:
        columns = [c for c in columns if c in frame.columns]
        frame = frame[columns]
    st.dataframe(frame, use_container_width=True, hide_index=True)

def csv_download(frame, filename, label):
    st.download_button(
        label,
        frame.to_csv(index=False).encode("utf-8"),
        filename,
        "text/csv"
    )

def get_project_column():
    return "WORK_RECOMMENDATION_DTL_ID"

recommended = df[df["IS_RECOMMENDED"]]
sanctioned = df[df["IS_SANCTIONED"]]
completed = df[df["IS_COMPLETED"]]

recommended_amount = safe_sum(recommended, "RECOMMENDED_AMOUNT")
sanctioned_amount = safe_sum(sanctioned, "SANCTION_AMOUNT")
actual_amount = safe_sum(completed, "ACTUAL_AMOUNT")

# =====================================================
# DATABASE FOR FEEDBACK AND ALERTS
# =====================================================
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT,
                name TEXT,
                message TEXT,
                created_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                details TEXT,
                created_at TEXT
            )
        """)

def save_feedback(project_id, name, message):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO feedback(project_id,name,message,created_at) VALUES(?,?,?,?)",
            (project_id, name, message, datetime.now().isoformat(timespec="seconds"))
        )

def save_alert(title, details):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO alerts(title,details,created_at) VALUES(?,?,?)",
            (title, details, datetime.now().isoformat(timespec="seconds"))
        )

init_db()

# =====================================================
# NAVIGATION
# =====================================================
pages = [
    "Overview",
    "Project Explorer",
    "Financial Intelligence",
    "AI Investigation",
    "Karnataka Insights",
    "Reports Centre",
    "AI Progress Detection",
    "Image Comparison",
    "Quality Screening",
    "GPS Verification",
    "GIS Project Map",
    "Delay Risk Prediction",
    "Budget Utilization",
    "AI Data Assistant",
    "Automated Reports",
    "Fraud & Anomaly Screening",
    "Citizen Feedback",
    "Smart Alerts"
]

st.sidebar.title("🏛️ Karnataka Portal")
st.sidebar.caption("MPLADS AI Monitor")
st.sidebar.divider()
page = st.sidebar.radio("NAVIGATION", pages)
st.sidebar.divider()
st.sidebar.caption(f"Project records: {len(df):,}")
st.sidebar.caption("AI flags are indicators for human review, not proof of fraud.")

# =====================================================
# 1. OVERVIEW
# =====================================================
if page == "Overview":
    st.title("Karnataka Public Development Portal")
    st.caption("MPLADS project, financial and development overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Projects", f"{len(df):,}")
    c2.metric("Constituencies", f"{df['CONSTITUENCY'].nunique():,}")
    c3.metric("Sanctioned Projects", f"{len(sanctioned):,}")
    c4.metric("Completed Projects", f"{len(completed):,}")

    st.subheader("Financial Overview")
    a, b, c = st.columns(3)
    a.metric("Recommended", money_crore(recommended_amount))
    b.metric("Sanctioned", money_crore(sanctioned_amount))
    c.metric("Actual Expenditure", money_crore(actual_amount))

    status = pd.DataFrame({
        "Stage": ["Recommended", "Sanctioned", "Completed"],
        "Projects": [len(recommended), len(sanctioned), len(completed)]
    })

    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            px.bar(status, x="Stage", y="Projects", color="Stage",
                   text="Projects", title="Projects by Stage"),
            use_container_width=True
        )
    with right:
        top = df["CONSTITUENCY"].value_counts().head(10).rename_axis(
            "Constituency"
        ).reset_index(name="Projects")
        st.plotly_chart(
            px.bar(top, x="Projects", y="Constituency", orientation="h",
                   title="Top 10 Constituencies"),
            use_container_width=True
        )

    st.subheader("AI Investigation Snapshot")
    anomaly_count = int(
        df["ANOMALY_STATUS"].str.lower().eq("anomaly").sum()
    )
    review_count = int(df["REVIEW_REASON"].str.strip().ne("").sum())

    x, y, z = st.columns(3)
    x.metric("Anomaly Flags", anomaly_count)
    y.metric("Manual Review Cases", review_count)
    z.metric("Records", len(df))

    st.info("Anomaly flags are statistical signals and must be verified.")

# =====================================================
# 2. PROJECT EXPLORER
# =====================================================
elif page == "Project Explorer":
    st.title("Project Explorer")

    search = st.text_input("Search by project ID, description or MP name")
    c1, c2, c3 = st.columns(3)

    constituencies = sorted(df["CONSTITUENCY"].dropna().unique().tolist())
    with c1:
        constituency = st.selectbox("Constituency", ["All"] + constituencies)
    with c2:
        stage = st.selectbox(
            "Stage", ["All", "Recommended", "Sanctioned", "Completed"]
        )
    with c3:
        ai_filter = st.selectbox(
            "AI Status", ["All", "Anomaly", "Normal", "Manual Review"]
        )

    filtered = df.copy()

    if search:
        mask = (
            filtered["WORK_RECOMMENDATION_DTL_ID"].astype(str).str.contains(
                search, case=False, na=False
            )
            | filtered["WORK_DESCRIPTION"].str.contains(
                search, case=False, na=False
            )
            | filtered["MP_NAME"].str.contains(search, case=False, na=False)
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
        filtered = filtered[
            filtered["ANOMALY_STATUS"].str.lower() == "anomaly"
        ]
    elif ai_filter == "Normal":
        filtered = filtered[
            filtered["ANOMALY_STATUS"].str.lower() == "normal"
        ]
    elif ai_filter == "Manual Review":
        filtered = filtered[filtered["REVIEW_REASON"].str.strip().ne("")]

    st.metric("Matching Projects", len(filtered))
    safe_table(filtered)
    csv_download(filtered, "MPLADS_Filtered_Projects.csv",
                 "Download Filtered Projects")

# =====================================================
# 3. FINANCIAL INTELLIGENCE
# =====================================================
elif page == "Financial Intelligence":
    st.title("Financial Intelligence")

    a, b, c = st.columns(3)
    a.metric("Recommended Amount", money_crore(recommended_amount))
    b.metric("Sanctioned Amount", money_crore(sanctioned_amount))
    c.metric("Actual Expenditure", money_crore(actual_amount))

    finance = pd.DataFrame({
        "Stage": ["Recommended", "Sanctioned", "Actual Expenditure"],
        "Amount (₹ Crore)": [
            recommended_amount / 10000000,
            sanctioned_amount / 10000000,
            actual_amount / 10000000
        ]
    })
    st.plotly_chart(
        px.bar(finance, x="Stage", y="Amount (₹ Crore)",
               color="Stage", text_auto=".2f"),
        use_container_width=True
    )

    st.subheader("Completed Project Expenditure")
    if not completed.empty:
        view = completed.copy()
        view["Difference"] = (
            pd.to_numeric(view["SANCTION_AMOUNT"], errors="coerce").fillna(0)
            - pd.to_numeric(view["ACTUAL_AMOUNT"], errors="coerce").fillna(0)
        )
        safe_table(view, [
            "WORK_RECOMMENDATION_DTL_ID", "WORK_DESCRIPTION",
            "CONSTITUENCY", "SANCTION_AMOUNT", "ACTUAL_AMOUNT", "Difference"
        ])
    else:
        st.warning("No completed projects found.")

# =====================================================
# 4. AI INVESTIGATION
# =====================================================
elif page == "AI Investigation":
    st.title("AI Anomaly Investigation")

    anomaly = df[df["ANOMALY_STATUS"].str.lower() == "anomaly"]
    normal = df[df["ANOMALY_STATUS"].str.lower() == "normal"]
    review = df[df["REVIEW_REASON"].str.strip().ne("")]

    a, b, c = st.columns(3)
    a.metric("Anomaly Predictions", len(anomaly))
    b.metric("Normal Predictions", len(normal))
    c.metric("Review Cases", len(review))

    st.warning("Anomaly does not mean fraud. Verify official records.")

    if "ANOMALY_V2" in df.columns:
        comparison = df[
            df["ANOMALY_STATUS"].ne("")
            & df["ANOMALY_V2"].notna()
            & df["ANOMALY_V2"].astype(str).ne("")
        ]
        if len(comparison):
            agreement = (
                comparison["ANOMALY_STATUS"].astype(str).str.lower()
                == comparison["ANOMALY_V2"].astype(str).str.lower()
            ).mean() * 100
            st.metric("Model Agreement", f"{agreement:.1f}%")

    st.subheader("Projects Requiring Review")
    safe_table(review)
    csv_download(review, "MPLADS_AI_Review.csv", "Download Review Cases")

# =====================================================
# 5. KARNATAKA INSIGHTS
# =====================================================
elif page == "Karnataka Insights":
    st.title("Karnataka Development Insights")

    summary = df.groupby("CONSTITUENCY", dropna=True).agg(
        Total_Projects=("WORK_RECOMMENDATION_DTL_ID", "count"),
        Recommended=("IS_RECOMMENDED", "sum"),
        Sanctioned=("IS_SANCTIONED", "sum"),
        Completed=("IS_COMPLETED", "sum")
    ).reset_index()

    summary["Completion Share (%)"] = (
        summary["Completed"]
        / summary["Sanctioned"].replace(0, np.nan) * 100
    )

    st.plotly_chart(
        px.bar(summary.sort_values("Total_Projects", ascending=False),
               x="CONSTITUENCY", y="Total_Projects",
               hover_data=["Recommended", "Sanctioned", "Completed"]),
        use_container_width=True
    )
    safe_table(summary.sort_values("Total_Projects", ascending=False))
    st.caption(
        "Completion share is a record ratio, not an on-time completion rate."
    )

# =====================================================
# 6. REPORTS CENTRE
# =====================================================
elif page == "Reports Centre":
    st.title("Reports Centre")
    csv_download(df, "MPLADS_All_Projects.csv", "Download All Projects")

    report = df.groupby("CONSTITUENCY", dropna=True).agg(
        Total_Projects=("WORK_RECOMMENDATION_DTL_ID", "count"),
        Recommended=("IS_RECOMMENDED", "sum"),
        Sanctioned=("IS_SANCTIONED", "sum"),
        Completed=("IS_COMPLETED", "sum")
    ).reset_index()
    csv_download(report, "MPLADS_Constituency_Summary.csv",
                 "Download Constituency Summary")

    review = df[df["REVIEW_REASON"].str.strip().ne("")]
    csv_download(review, "MPLADS_AI_Review_Cases.csv",
                 "Download AI Review Cases")

# =====================================================
# 7. AI PROGRESS DETECTION
# =====================================================
elif page == "AI Progress Detection":
    st.title("Project Progress Inspection")
    st.caption("Record inspection observations. This is a manual progress log.")

    project_id = st.text_input("Project ID")
    progress = st.slider("Observed completion percentage", 0, 100, 0)
    notes = st.text_area("Inspection observations")

    if st.button("Save Progress Observation"):
        if project_id.strip():
            st.session_state.setdefault("progress_logs", [])
            st.session_state.progress_logs.append({
                "Project ID": project_id,
                "Progress (%)": progress,
                "Notes": notes,
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            st.success("Progress observation saved for this session.")
        else:
            st.error("Enter a project ID.")

    if st.session_state.get("progress_logs"):
        safe_table(pd.DataFrame(st.session_state.progress_logs))

# =====================================================
# 8. IMAGE COMPARISON
# =====================================================
elif page == "Image Comparison":
    st.title("Project Image Comparison")
    st.caption("Upload before and after images for a basic visual difference check.")

    before_file = st.file_uploader("Before image", type=["png", "jpg", "jpeg"])
    after_file = st.file_uploader("After image", type=["png", "jpg", "jpeg"])

    if before_file and after_file:
        before = Image.open(before_file).convert("RGB")
        after = Image.open(after_file).convert("RGB")

        left, right = st.columns(2)
        left.image(before, caption="Before", use_container_width=True)
        right.image(after, caption="After", use_container_width=True)

        if st.button("Compare Images"):
            after_resized = after.resize(before.size)
            a = np.asarray(before, dtype=np.float32)
            b = np.asarray(after_resized, dtype=np.float32)
            difference = float(np.mean(np.abs(a - b)) / 255 * 100)
            st.metric("Average Pixel Difference", f"{difference:.2f}%")
            st.info(
                "This is a pixel-difference measurement only. It does not "
                "confirm construction progress, authenticity or project quality."
            )

# =====================================================
# 9. QUALITY SCREENING
# =====================================================
elif page == "Quality Screening":
    st.title("Image Quality Screening")
    st.caption("Basic image clarity check, not engineering quality certification.")

    uploaded = st.file_uploader(
        "Upload project photograph", type=["png", "jpg", "jpeg"]
    )
    if uploaded:
        image = Image.open(uploaded).convert("L")
        st.image(image, caption="Uploaded photograph", use_container_width=True)
        arr = np.asarray(image, dtype=np.float32)
        sharpness = float(
            np.var(
                arr[:-2, :-2] - arr[2:, 2:]
            )
        ) if arr.shape[0] > 2 and arr.shape[1] > 2 else 0

        st.metric("Image Sharpness Indicator", f"{sharpness:.2f}")
        st.caption(
            "A low indicator may mean the image is blurred. It does not "
            "measure construction quality."
        )

# =====================================================
# 10. GPS VERIFICATION
# =====================================================
elif page == "GPS Verification":
    st.title("GPS Coordinate Verification")
    st.caption("Enter reported and reference coordinates to calculate distance.")

    a, b = st.columns(2)
    with a:
        lat1 = st.number_input("Reported latitude", value=12.9716, format="%.6f")
        lon1 = st.number_input("Reported longitude", value=77.5946, format="%.6f")
    with b:
        lat2 = st.number_input("Reference latitude", value=12.9716, format="%.6f")
        lon2 = st.number_input("Reference longitude", value=77.5946, format="%.6f")

    if st.button("Calculate GPS Distance"):
        valid = (
            -90 <= lat1 <= 90 and -90 <= lat2 <= 90
            and -180 <= lon1 <= 180 and -180 <= lon2 <= 180
        )
        if valid:
            p1, p2 = np.radians(lat1), np.radians(lat2)
            dlat = np.radians(lat2 - lat1)
            dlon = np.radians(lon2 - lon1)
            h = (
                np.sin(dlat / 2) ** 2
                + np.cos(p1) * np.cos(p2) * np.sin(dlon / 2) ** 2
            )
            distance = 6371000 * 2 * np.arcsin(np.sqrt(h))
            st.metric("Distance", f"{distance:.2f} metres")
        else:
            st.error("Enter valid latitude and longitude values.")

# =====================================================
# 11. GIS PROJECT MAP
# =====================================================
elif page == "GIS Project Map":
    st.title("GIS Project Map")

    if {"LATITUDE", "LONGITUDE"}.issubset(df.columns):
        mapped = df.dropna(subset=["LATITUDE", "LONGITUDE"]).copy()
        mapped = mapped[
            mapped["LATITUDE"].between(-90, 90)
            & mapped["LONGITUDE"].between(-180, 180)
        ]
        if not mapped.empty:
            st.map(mapped.rename(
                columns={"LATITUDE": "lat", "LONGITUDE": "lon"}
            )[["lat", "lon"]])
            safe_table(mapped, [
                "WORK_RECOMMENDATION_DTL_ID", "WORK_DESCRIPTION",
                "CONSTITUENCY", "LATITUDE", "LONGITUDE"
            ])
        else:
            st.warning("No valid project coordinates are available.")
    else:
        st.warning(
            "Your current dataset has no LATITUDE and LONGITUDE columns. "
            "Upload verified project coordinates to enable mapping."
        )

# =====================================================
# 12. DELAY RISK PREDICTION
# =====================================================
elif page == "Delay Risk Prediction":
    st.title("Project Delay Risk Screening")

    date_col = first_existing(df.columns, [
        "SANCTION_DATE", "WORK_SANCTION_DATE", "DATE_OF_SANCTION"
    ])
    completion_date_col = first_existing(df.columns, [
        "COMPLETION_DATE", "WORK_COMPLETION_DATE", "DATE_OF_COMPLETION"
    ])

    if date_col:
        dates = pd.to_datetime(df[date_col], errors="coerce")
        today = pd.Timestamp.today().normalize()
        result = df.copy()
        result["Sanction Date Parsed"] = dates
        result["Days Since Sanction"] = (today - dates).dt.days
        result["Delay Screening"] = np.where(
            result["IS_COMPLETED"], "Completed",
            np.where(
                result["Days Since Sanction"] > 365,
                "Long pending - review",
                "No date-based flag"
            )
        )
        safe_table(result, [
            "WORK_RECOMMENDATION_DTL_ID", "WORK_DESCRIPTION",
            "CONSTITUENCY", date_col, "Days Since Sanction", "Delay Screening"
        ])
        st.caption(
            "This is a simple age-based screening rule, not a trained delay model."
        )
    else:
        st.warning(
            "No sanction date column was found. Add verified sanction dates "
            "to enable date-based delay screening."
        )

# =====================================================
# 13. BUDGET UTILIZATION
# =====================================================
elif page == "Budget Utilization":
    st.title("Budget Utilization Analysis")

    budget_col = first_existing(df.columns, [
        "SANCTION_AMOUNT", "RECOMMENDED_AMOUNT"
    ])
    expenditure_col = "ACTUAL_AMOUNT"

    if budget_col:
        budget = pd.to_numeric(df[budget_col], errors="coerce").fillna(0).sum()
        expenditure = safe_sum(df, expenditure_col)
        utilization = expenditure / budget * 100 if budget > 0 else 0

        a, b, c = st.columns(3)
        a.metric("Budget / Sanction", money_crore(budget))
        b.metric("Recorded Expenditure", money_crore(expenditure))
        c.metric("Utilization", f"{utilization:.2f}%")

        st.progress(min(max(utilization / 100, 0.0), 1.0))
        st.caption(
            "Calculated from available dataset totals. Interpret only after "
            "confirming that budget and expenditure refer to comparable records."
        )
    else:
        st.warning("No budget amount column is available.")

# =====================================================
# 14. AI DATA ASSISTANT
# =====================================================
elif page == "AI Data Assistant":
    st.title("MPLADS Data Assistant")
    question = st.text_input(
        "Ask about the dataset",
        placeholder="Example: How many projects are completed?"
    )

    if question:
        q = question.lower()
        if "completed" in q:
            st.write(f"Completed project records: **{len(completed):,}**")
        elif "sanction" in q:
            st.write(f"Sanctioned project records: **{len(sanctioned):,}**")
        elif "recommend" in q:
            st.write(f"Recommended project records: **{len(recommended):,}**")
        elif "constituenc" in q:
            st.write(
                f"Number of constituencies: **{df['CONSTITUENCY'].nunique():,}**"
            )
        elif "anomal" in q or "flag" in q:
            count = int(
                df["ANOMALY_STATUS"].str.lower().eq("anomaly").sum()
            )
            st.write(f"Existing anomaly flags: **{count:,}**")
        elif "amount" in q or "expenditure" in q or "financial" in q:
            st.write(f"Recommended: **{money_crore(recommended_amount)}**")
            st.write(f"Sanctioned: **{money_crore(sanctioned_amount)}**")
            st.write(f"Actual expenditure: **{money_crore(actual_amount)}**")
        else:
            st.info(
                "I can answer basic questions about completed, sanctioned, "
                "recommended projects, constituencies, anomaly flags and amounts."
            )

    st.caption(
        "This is a rule-based dataset assistant, not a connected large language model."
    )

# =====================================================
# 15. AUTOMATED REPORTS
# =====================================================
elif page == "Automated Reports":
    st.title("Automated Report Generator")

    constituency = st.selectbox(
        "Choose constituency",
        ["All"] + sorted(df["CONSTITUENCY"].dropna().unique().tolist())
    )
    report = df.copy()
    if constituency != "All":
        report = report[report["CONSTITUENCY"] == constituency]

    st.metric("Records in report", len(report))
    safe_table(report.head(100))
    csv_download(report, "MPLADS_Automated_Report.csv", "Download Report CSV")

    report_text = (
        "KARNATAKA MPLADS REPORT\n"
        f"Generated: {datetime.now()}\n"
        f"Constituency: {constituency}\n"
        f"Total records: {len(report)}\n"
        f"Recommended: {int(report['IS_RECOMMENDED'].sum())}\n"
        f"Sanctioned: {int(report['IS_SANCTIONED'].sum())}\n"
        f"Completed: {int(report['IS_COMPLETED'].sum())}\n"
    )
    st.download_button(
        "Download Summary TXT",
        report_text,
        "MPLADS_Report_Summary.txt",
        "text/plain"
    )

# =====================================================
# 16. FRAUD & ANOMALY SCREENING
# =====================================================
elif page == "Fraud & Anomaly Screening":
    st.title("Financial Anomaly Screening")
    st.warning(
        "This tool identifies unusual numerical patterns only. It cannot "
        "determine fraud, corruption or misconduct."
    )

    from sklearn.ensemble import IsolationForest

    features = ["RECOMMENDED_AMOUNT", "SANCTION_AMOUNT", "ACTUAL_AMOUNT"]
    available = [c for c in features if c in df.columns]

    if len(available) >= 2 and len(df) >= 10:
        model_data = df[available].apply(
            pd.to_numeric, errors="coerce"
        ).replace([np.inf, -np.inf], np.nan)
        valid_rows = model_data.dropna()

        if len(valid_rows) >= 10:
            contamination = st.slider(
                "Expected unusual-record proportion",
                min_value=0.01, max_value=0.20, value=0.05, step=0.01
            )
            if st.button("Run Anomaly Screening"):
                model = IsolationForest(
                    contamination=contamination,
                    random_state=42
                )
                predictions = model.fit_predict(valid_rows)
                result = df.loc[valid_rows.index].copy()
                result["SCREENING_RESULT"] = np.where(
                    predictions == -1, "Review", "No statistical flag"
                )
                result["ANOMALY_SCORE"] = -model.decision_function(valid_rows)
                flagged = result[
                    result["SCREENING_RESULT"] == "Review"
                ].sort_values("ANOMALY_SCORE", ascending=False)

                st.metric("Records flagged for review", len(flagged))
                safe_table(flagged)
                csv_download(
                    flagged, "MPLADS_Statistical_Review.csv",
                    "Download Flagged Records"
                )
        else:
            st.warning("Not enough complete financial records to run screening.")
    else:
        st.warning("At least two financial columns and ten records are required.")

# =====================================================
# 17. CITIZEN FEEDBACK
# =====================================================
elif page == "Citizen Feedback":
    st.title("Citizen Feedback Portal")
    st.caption("Submit a project-related observation or feedback.")

    project_id = st.text_input("Project ID (if known)")
    name = st.text_input("Your name (optional)")
    message = st.text_area("Feedback / Observation")

    if st.button("Submit Feedback"):
        if message.strip():
            save_feedback(project_id, name, message)
            st.success("Feedback submitted.")
        else:
            st.error("Please enter your feedback.")

    with sqlite3.connect(DB_PATH) as conn:
        feedback = pd.read_sql_query(
            "SELECT * FROM feedback ORDER BY id DESC", conn
        )
    st.subheader("Submitted Feedback")
    safe_table(feedback)

# =====================================================
# 18. SMART ALERTS
# =====================================================
elif page == "Smart Alerts":
    st.title("Smart Monitoring Alerts")

    anomaly_count = int(
        df["ANOMALY_STATUS"].str.lower().eq("anomaly").sum()
    )
    review_count = int(df["REVIEW_REASON"].str.strip().ne("").sum())

    if anomaly_count:
        st.warning(f"{anomaly_count} existing anomaly flags require review.")
    if review_count:
        st.info(f"{review_count} records contain review reasons.")
    if not anomaly_count and not review_count:
        st.success("No existing anomaly or review flags found in the dataset.")

    title = st.text_input("Alert title")
    details = st.text_area("Alert details")

    if st.button("Save Alert"):
        if title.strip() and details.strip():
            save_alert(title, details)
            st.success("Alert saved.")
        else:
            st.error("Enter both alert title and details.")

    with sqlite3.connect(DB_PATH) as conn:
        alerts = pd.read_sql_query(
            "SELECT * FROM alerts ORDER BY id DESC", conn
        )
    st.subheader("Saved Alerts")
    safe_table(alerts)

# =====================================================
# FOOTER
# =====================================================
st.divider()
st.caption(
    "Karnataka Public Development Portal | MPLADS AI Monitor | "
    "Decision-support tool. Verify all findings against official records."
)
