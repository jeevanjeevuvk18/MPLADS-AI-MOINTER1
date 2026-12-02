import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import re
from pathlib import Path

# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Karnataka MPLADS Infrastructure Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# IMAGE SOURCES
# Illustrative photos - replace with actual project photos
# when available.
# =========================================================
EMBLEM = (
    "https://commons.wikimedia.org/wiki/Special:FilePath/"
    "Seal_of_Karnataka.svg"
)

KARNATAKA_MAP = (
    "https://commons.wikimedia.org/wiki/Special:FilePath/"
    "Political_map_of_Indian_state_of_Karnataka.png"
)

VIDHANA = (
    "https://commons.wikimedia.org/wiki/Special:FilePath/"
    "Vidhana_Soudha_in_Bengaluru.jpg"
)

GALLERY = [
    {
        "title": "Roads and Highway Development",
        "description": "Road construction and connectivity infrastructure",
        "image": "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1200"
    },
    {
        "title": "Bridges and Public Infrastructure",
        "description": "Bridge construction and public connectivity",
        "image": "https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=1200"
    },
    {
        "title": "Government Buildings",
        "description": "Public buildings and community facilities",
        "image": "https://images.unsplash.com/photo-1487958449943-2429e8be8625?w=1200"
    },
    {
        "title": "Rural Development",
        "description": "Rural roads and community infrastructure",
        "image": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=1200"
    },
]

# =========================================================
# GOVERNMENT-INSPIRED DESIGN
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f4f7f2;
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.gov-header {
    background: linear-gradient(110deg, #063b2b, #087443);
    color: white;
    padding: 22px 25px;
    border-radius: 16px;
    border-bottom: 5px solid #d5ad48;
    box-shadow: 0 7px 22px rgba(0,0,0,.13);
    margin-bottom: 18px;
}

.gov-header h1 {
    color: white;
    font-size: 27px;
    margin: 0;
    font-weight: 800;
}

.gov-header p {
    color: #e6f3e9;
    margin: 5px 0 0 0;
    font-size: 14px;
}

.eyebrow {
    color: #f4d77f;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 700;
    text-transform: uppercase;
}

.hero {
    min-height: 300px;
    border-radius: 18px;
    background:
      linear-gradient(90deg, rgba(0,35,24,.88), rgba(0,35,24,.35)),
      url("https://commons.wikimedia.org/wiki/Special:FilePath/Vidhana_Soudha_in_Bengaluru.jpg");
    background-size: cover;
    background-position: center 45%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 35px;
    color: white;
    margin: 18px 0 24px 0;
    box-shadow: 0 8px 24px rgba(0,0,0,.13);
}

.hero h1 {
    color: white;
    font-size: 34px;
    max-width: 700px;
    line-height: 1.2;
    margin-bottom: 12px;
}

.hero p {
    color: #f1f6ef;
    max-width: 650px;
    font-size: 16px;
}

.hero-tag {
    background: #d5ad48;
    color: #183b2c;
    width: fit-content;
    padding: 7px 13px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
    margin-bottom: 12px;
}

.section-heading {
    color: #104a32;
    font-size: 22px;
    font-weight: 800;
    border-left: 5px solid #d5ad48;
    padding-left: 12px;
    margin: 26px 0 15px 0;
}

.metric-card {
    background: white;
    border: 1px solid #e3eae3;
    border-radius: 14px;
    padding: 17px;
    min-height: 115px;
    box-shadow: 0 3px 12px rgba(0,0,0,.045);
}

.metric-label {
    color: #65766a;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
}

.metric-value {
    color: #075b38;
    font-size: 27px;
    font-weight: 800;
    margin-top: 7px;
}

.metric-note {
    color: #859188;
    font-size: 11px;
}

.photo-card {
    background: white;
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid #e5ebe5;
    box-shadow: 0 4px 15px rgba(0,0,0,.07);
    margin-bottom: 12px;
}

.photo-card img {
    width: 100%;
    height: 190px;
    object-fit: cover;
}

.photo-info {
    padding: 14px;
}

.photo-info h4 {
    color: #104a32;
    font-size: 16px;
    margin: 0 0 5px 0;
}

.photo-info p {
    color: #6d786f;
    font-size: 12px;
    margin: 0;
}

.notice {
    background: #fff9e9;
    border-left: 4px solid #d5ad48;
    padding: 12px 15px;
    border-radius: 7px;
    color: #574b2c;
    font-size: 12px;
}

footer {
    visibility: hidden;
}

[data-testid="stSidebar"] {
    background: #edf4ee;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #075b38;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# HELPER FUNCTIONS
# =========================================================
def clean_name(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())

def find_column(df, possible_names):
    if df is None or df.empty:
        return None

    columns = {clean_name(c): c for c in df.columns}

    for name in possible_names:
        key = clean_name(name)
        if key in columns:
            return columns[key]

    for col in df.columns:
        key = clean_name(col)
        for name in possible_names:
            if clean_name(name) in key or key in clean_name(name):
                return col

    return None

def read_csv_safely(file):
    if file is None:
        return pd.DataFrame()

    try:
        return pd.read_csv(file)
    except Exception:
        try:
            file.seek(0)
            return pd.read_csv(file, encoding="latin1")
        except Exception:
            return pd.DataFrame()

def money_value(df, column):
    if column is None or df.empty:
        return 0

    values = (
        df[column].astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace("Rs.", "", regex=False)
        .str.replace("INR", "", regex=False)
    )

    values = pd.to_numeric(
        values.str.extract(r"(-?\d+\.?\d*)")[0],
        errors="coerce"
    )

    return values.sum(skipna=True)

def format_money(value):
    if value >= 10000000:
        return f"₹{value / 10000000:.2f} Cr"
    if value >= 100000:
        return f"₹{value / 100000:.2f} L"
    return f"₹{value:,.0f}"

def metric(label, value, note="Based on uploaded data"):
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)

def section(title):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )

def get_status(df):
    col = find_column(
        df,
        ["status", "project status", "work status", "completion status"]
    )
    if col is None:
        return None
    return col

def prepare_status(df):
    if df.empty:
        return pd.DataFrame()

    status_col = get_status(df)
    if status_col is None:
        return pd.DataFrame()

    result = df.copy()
    result["_status"] = (
        result[status_col].astype(str).str.strip().str.title()
    )
    return result

# =========================================================
# LOAD EXISTING DATA FILES
# =========================================================
BASE_DIR = Path(__file__).parent

def load_local_csv(filename):
    path = BASE_DIR / filename
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()

local_recommended = load_local_csv("mplads_recommended.csv")
local_sanctioned = load_local_csv("mplads_sanctioned.csv")
local_completed = load_local_csv("mplads_completed.csv")

# =========================================================
# SIDEBAR
# =========================================================
st.sidebar.image(EMBLEM, width=105)
st.sidebar.markdown("## Karnataka MPLADS")
st.sidebar.caption("Infrastructure Development & Monitoring")

st.sidebar.markdown("---")
st.sidebar.markdown("### Upload / Update Data")

recommended_upload = st.sidebar.file_uploader(
    "Recommended Projects CSV",
    type=["csv"],
    key="recommended"
)

sanctioned_upload = st.sidebar.file_uploader(
    "Sanctioned Projects CSV",
    type=["csv"],
    key="sanctioned"
)

completed_upload = st.sidebar.file_uploader(
    "Completed Projects CSV",
    type=["csv"],
    key="completed"
)

geojson_upload = st.sidebar.file_uploader(
    "Karnataka District GeoJSON (optional)",
    type=["geojson", "json"],
    key="geojson"
)

st.sidebar.markdown("---")
page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Home",
        "Project Dashboard",
        "District Intelligence",
        "Infrastructure Gallery",
        "Financial Analysis",
        "MP & Constituency",
        "Project Explorer",
        "Data Quality"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Academic project prototype | MPLADS monitoring concept"
)

# =========================================================
# DATA SELECTION
# =========================================================
recommended = (
    read_csv_safely(recommended_upload)
    if recommended_upload else local_recommended
)

sanctioned = (
    read_csv_safely(sanctioned_upload)
    if sanctioned_upload else local_sanctioned
)

completed = (
    read_csv_safely(completed_upload)
    if completed_upload else local_completed
)

frames = [
    df for df in [recommended, sanctioned, completed]
    if not df.empty
]

all_projects = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

# =========================================================
# HEADER
# =========================================================
h1, h2 = st.columns([1, 7])

with h1:
    st.image(EMBLEM, width=95)

with h2:
    st.markdown("""
    <div class="gov-header">
      <div class="eyebrow">Karnataka • Public Infrastructure</div>
      <h1>MPLADS Infrastructure Development Portal</h1>
      <p>Project monitoring • District intelligence • Financial overview</p>
    </div>
    """, unsafe_allow_html=True)

# =========================================================
# HOME
# =========================================================
if page == "Home":

    st.markdown("""
    <div class="hero">
      <div class="hero-tag">KARNATAKA DEVELOPMENT MONITORING</div>
      <h1>Building Better Infrastructure for a Better Karnataka</h1>
      <p>
      A unified project dashboard concept for monitoring recommended,
      sanctioned and completed MPLADS development works across Karnataka.
      </p>
    </div>
    """, unsafe_allow_html=True)

    section("Infrastructure at a Glance")

    total_projects = len(all_projects)

    status_df = prepare_status(all_projects)
    if not status_df.empty:
        completed_count = status_df["_status"].str.contains(
            "complete", na=False
        ).sum()
        pending_count = status_df["_status"].str.contains(
            "pending|progress|ongoing|not started", na=False
        ).sum()
    else:
        completed_count = len(completed)
        pending_count = max(total_projects - completed_count, 0)

    amount_col = find_column(
        all_projects,
        [
            "amount", "project cost", "sanctioned amount",
            "estimated cost", "fund amount", "expenditure"
        ]
    )

    total_amount = money_value(all_projects, amount_col)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric("Total project records", f"{total_projects:,}")
    with c2:
        metric("Completed records", f"{completed_count:,}")
    with c3:
        metric("Pending / ongoing", f"{pending_count:,}")
    with c4:
        metric("Recorded project value", format_money(total_amount))

    section("Karnataka State Overview")

    left, right = st.columns([1, 1])

    with left:
        st.image(
            KARNATAKA_MAP,
            caption="Karnataka state district map — reference image",
            use_container_width=True
        )

    with right:
        st.markdown("### District-focused development")
        st.write(
            "Explore project records, district-level distribution, "
            "financial details and implementation progress."
        )
        st.markdown("""
        - Roads and connectivity
        - Public buildings and community facilities
        - Rural infrastructure
        - Local development works
        """)
        st.info(
            "For interactive district-level mapping, upload the "
            "Karnataka districts GeoJSON file in the sidebar."
        )

    section("Infrastructure Development Showcase")

    cols = st.columns(2)
    for i, item in enumerate(GALLERY):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="photo-card">
              <img src="{item['image']}" />
              <div class="photo-info">
                <h4>{item['title']}</h4>
                <p>{item['description']}</p>
              </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class="notice">
    <b>Photo note:</b> These are illustrative infrastructure photographs.
    They are not verified photographs of individual MPLADS projects.
    Upload actual project images to use them as project evidence.
    </div>
    """, unsafe_allow_html=True)

# =========================================================
# PROJECT DASHBOARD
# =========================================================
elif page == "Project Dashboard":

    section("Project Dashboard")

    if all_projects.empty:
        st.warning(
            "No project data found. Keep your CSV files in the same "
            "GitHub folder as app.py or upload them using the sidebar."
        )
    else:
        status_col = find_column(
            all_projects,
            ["status", "project status", "work status"]
        )
        district_col = find_column(
            all_projects,
            ["district", "district name"]
        )
        amount_col = find_column(
            all_projects,
            ["amount", "project cost", "sanctioned amount", "estimated cost"]
        )

        a, b, c = st.columns(3)
        with a:
            metric("Project records", f"{len(all_projects):,}")
        with b:
            metric(
                "Districts represented",
                all_projects[district_col].nunique()
                if district_col else "Not available"
            )
        with c:
            metric(
                "Total recorded value",
                format_money(money_value(all_projects, amount_col))
            )

        if status_col:
            status_counts = (
                all_projects[status_col].fillna("Not specified")
                .astype(str).value_counts().reset_index()
            )
            status_counts.columns = ["Status", "Projects"]

            fig = px.pie(
                status_counts,
                names="Status",
                values="Projects",
                hole=0.55,
                title="Project Status Distribution"
            )
            fig.update_layout(template="plotly_white")
            st.plotly_chart(fig, use_container_width=True)

        if district_col:
            district_counts = (
                all_projects[district_col].fillna("Not specified")
                .astype(str).value_counts().head(15)
                .reset_index()
            )
            district_counts.columns = ["District", "Projects"]

            fig = px.bar(
                district_counts,
                x="Projects",
                y="District",
                orientation="h",
                title="Top Districts by Project Records",
                color="Projects",
                color_continuous_scale=["#b9d9c5", "#075b38"]
            )
            fig.update_layout(
                template="plotly_white",
                yaxis={"categoryorder": "total ascending"}
            )
            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(all_projects, use_container_width=True)

# =========================================================
# DISTRICT INTELLIGENCE
# =========================================================
elif page == "District Intelligence":

    section("Karnataka District Intelligence")

    district_col = find_column(
        all_projects,
        ["district", "district name"]
    )

    if all_projects.empty or district_col is None:
        st.warning(
            "District data is not available. Upload a CSV containing "
            "a District or District Name column."
        )
    else:
        district_summary = (
            all_projects.groupby(district_col, dropna=False)
            .size().reset_index(name="Projects")
        )
        district_summary.columns = ["District", "Projects"]

        st.markdown("### District project distribution")
        st.dataframe(
            district_summary.sort_values("Projects", ascending=False),
            use_container_width=True
        )

        st.markdown("### Interactive district map")

        if geojson_upload is not None:
            try:
                geojson_data = json.load(geojson_upload)

                features = geojson_data.get("features", [])
                if not features:
                    st.error("The uploaded GeoJSON has no features.")
                else:
                    props = features[0].get("properties", {})
                    property_options = list(props.keys())

                    selected_property = st.selectbox(
                        "Select district-name field in GeoJSON",
                        property_options
                    )

                    geo_names = [
                        str(f.get("properties", {}).get(selected_property, ""))
                        for f in features
                    ]

                    map_df = district_summary.copy()
                    map_df["District_key"] = (
                        map_df["District"].astype(str).str.lower().str.strip()
                    )

                    fig = px.choropleth(
                        map_df,
                        geojson=geojson_data,
                        locations="District",
                        featureidkey=f"properties.{selected_property}",
                        color="Projects",
                        hover_name="District",
                        hover_data={"Projects": True},
                        color_continuous_scale=["#e4f2e8", "#087443", "#063b2b"],
                        title="MPLADS Project Records by District"
                    )

                    fig.update_geos(
                        fitbounds="locations",
                        visible=False
                    )
                    fig.update_layout(
                        template="plotly_white",
                        height=650,
                        margin=dict(l=0, r=0, t=55, b=0)
                    )
                    st.plotly_chart(fig, use_container_width=True)

            except Exception as e:
                st.error(f"Could not read GeoJSON: {e}")
        else:
            st.info(
                "Upload a Karnataka district GeoJSON file in the sidebar "
                "to activate the interactive choropleth map."
            )
            st.image(
                KARNATAKA_MAP,
                caption="Karnataka district reference map",
                use_container_width=True
            )

# =========================================================
# INFRASTRUCTURE GALLERY
# =========================================================
elif page == "Infrastructure Gallery":

    section("Karnataka Infrastructure Gallery")

    st.write(
        "A visual showcase of infrastructure categories relevant to "
        "public development and MPLADS project monitoring."
    )

    for start in range(0, len(GALLERY), 2):
        cols = st.columns(2)
        for j, item in enumerate(GALLERY[start:start + 2]):
            with cols[j]:
                st.image(
                    item["image"],
                    use_container_width=True
                )
                st.subheader(item["title"])
                st.caption(item["description"])

    st.markdown("""
    <div class="notice">
    These photographs are illustrative examples, not evidence that a
    particular project was funded or completed under MPLADS.
    </div>
    """, unsafe_allow_html=True)

# =========================================================
# FINANCIAL ANALYSIS
# =========================================================
elif page == "Financial Analysis":

    section("Financial Analysis")

    if all_projects.empty:
        st.warning("Upload project CSV data to view financial analysis.")
    else:
        amount_col = find_column(
            all_projects,
            [
                "amount", "project cost", "sanctioned amount",
                "estimated cost", "expenditure", "fund amount"
            ]
        )

        district_col = find_column(
            all_projects,
            ["district", "district name"]
        )

        if amount_col is None:
            st.warning(
                "No amount or project cost column was detected. "
                "Please check your CSV column headings."
            )
        else:
            financial_df = all_projects.copy()
            financial_df["_amount"] = pd.to_numeric(
                financial_df[amount_col].astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("₹", "", regex=False)
                .str.extract(r"(-?\d+\.?\d*)")[0],
                errors="coerce"
            ).fillna(0)

            total = financial_df["_amount"].sum()
            metric("Total recorded project amount", format_money(total))

            if district_col:
                district_finance = (
                    financial_df.groupby(district_col)["_amount"]
                    .sum().reset_index()
                )
                district_finance.columns = ["District", "Amount"]

                fig = px.bar(
                    district_finance.sort_values(
                        "Amount", ascending=False
                    ).head(15),
                    x="District",
                    y="Amount",
                    title="District-wise Recorded Project Amount",
                    color="Amount",
                    color_continuous_scale=["#b9d9c5", "#075b38"]
                )
                fig.update_layout(template="plotly_white")
                st.plotly_chart(fig, use_container_width=True)

            st.dataframe(
                financial_df,
                use_container_width=True
            )

# =========================================================
# MP & CONSTITUENCY
# =========================================================
elif page == "MP & Constituency":

    section("MP & Constituency Analysis")

    mp_col = find_column(
        all_projects,
        ["mp name", "member of parliament", "mp", "member name"]
    )
    constituency_col = find_column(
        all_projects,
        ["constituency", "parliamentary constituency"]
    )

    if all_projects.empty:
        st.warning("Upload project data to view this section.")
    elif mp_col is None and constituency_col is None:
        st.warning(
            "MP or constituency columns were not detected in your CSV."
        )
    else:
        selected_col = mp_col if mp_col else constituency_col

        summary = (
            all_projects.groupby(selected_col, dropna=False)
            .size().reset_index(name="Projects")
            .sort_values("Projects", ascending=False)
        )
        summary.columns = ["MP / Constituency", "Projects"]

        fig = px.bar(
            summary,
            x="MP / Constituency",
            y="Projects",
            title="Project Records by MP / Constituency",
            color="Projects",
            color_continuous_scale=["#b9d9c5", "#075b38"]
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(summary, use_container_width=True)

# =========================================================
# PROJECT EXPLORER
# =========================================================
elif page == "Project Explorer":

    section("Project Explorer")

    if all_projects.empty:
        st.warning("No project records are available.")
    else:
        filtered = all_projects.copy()

        district_col = find_column(
            filtered,
            ["district", "district name"]
        )
        status_col = find_column(
            filtered,
            ["status", "project status", "work status"]
        )

        if district_col:
            districts = sorted(
                filtered[district_col].dropna().astype(str).unique()
            )
            selected_district = st.selectbox(
                "Filter by district",
                ["All Districts"] + districts
            )
            if selected_district != "All Districts":
                filtered = filtered[
                    filtered[district_col].astype(str) == selected_district
                ]

        if status_col:
            statuses = sorted(
                filtered[status_col].dropna().astype(str).unique()
            )
            selected_status = st.selectbox(
                "Filter by project status",
                ["All Statuses"] + statuses
            )
            if selected_status != "All Statuses":
                filtered = filtered[
                    filtered[status_col].astype(str) == selected_status
                ]

        st.write(f"**Matching project records: {len(filtered):,}**")
        st.dataframe(filtered, use_container_width=True)

        csv_data = filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered projects CSV",
            data=csv_data,
            file_name="karnataka_mplads_filtered_projects.csv",
            mime="text/csv"
        )

# =========================================================
# DATA QUALITY
# =========================================================
elif page == "Data Quality":

    section("Data Quality & Source Information")

    sources = {
        "Recommended Projects": recommended,
        "Sanctioned Projects": sanctioned,
        "Completed Projects": completed
    }

    for name, df in sources.items():
        st.markdown(f"### {name}")
        if df.empty:
            st.warning("No data loaded.")
        else:
            q1, q2, q3 = st.columns(3)
            with q1:
                metric("Rows", f"{len(df):,}")
            with q2:
                metric("Columns", f"{len(df.columns):,}")
            with q3:
                metric("Missing cells", f"{int(df.isna().sum().sum()):,}")

            with st.expander("View column names and sample records"):
                st.write(list(df.columns))
                st.dataframe(df.head(10), use_container_width=True)

    st.markdown("""
    <div class="notice">
    Dashboard calculations depend on the uploaded CSV data and detected
    column names. Please verify totals and project statuses against the
    original official records before presenting them as factual figures.
    </div>
    """, unsafe_allow_html=True)

# =========================================================
# FOOTER
# =========================================================
st.markdown("---")
st.markdown(
    "<center style='color:#718076;font-size:12px;'>"
    "Karnataka MPLADS Infrastructure Development & Monitoring Portal"
    "<br>Academic project prototype • Data subject to verification"
    "</center>",
    unsafe_allow_html=True
)
