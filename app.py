import streamlit as st
import pandas as pd
import plotly.express as px
import json
import re
from pathlib import Path

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Karnataka MPLADS Infrastructure Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# ASSET PATHS AND IMAGE SOURCES
# ==========================================================

ASSETS = Path("assets")
ASSETS.mkdir(exist_ok=True)

VIDHANA_IMAGE = (
    "https://commons.wikimedia.org/wiki/Special:FilePath/"
    "Vidhan_saudha.jpg"
)

EMBLEM_IMAGE = (
    "https://commons.wikimedia.org/wiki/Special:FilePath/"
    "Seal_of_Karnataka.svg"
)

# ==========================================================
# GOVERNMENT WEBSITE STYLE
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: Inter, sans-serif;
}

.stApp {
    background: #f5f7f3;
}

[data-testid="stSidebar"] {
    background: #123d2b;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.gov-top {
    background: #174b32;
    color: white;
    padding: 9px 20px;
    font-size: 12px;
    text-align: center;
    letter-spacing: .4px;
}

.gov-header {
    background: white;
    padding: 17px 22px;
    border-bottom: 4px solid #d9a928;
    display: flex;
    align-items: center;
    gap: 18px;
    border-radius: 0 0 8px 8px;
}

.gov-title {
    color: #174b32;
    font-size: 23px;
    font-weight: 800;
}

.gov-subtitle {
    color: #68766d;
    font-size: 13px;
}

.hero {
    min-height: 340px;
    border-radius: 12px;
    background:
      linear-gradient(90deg,
      rgba(8, 43, 28, .88),
      rgba(8, 43, 28, .32)),
      url("https://commons.wikimedia.org/wiki/Special:FilePath/Vidhan_saudha.jpg");
    background-size: cover;
    background-position: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 35px;
    color: white;
    margin-top: 18px;
    margin-bottom: 20px;
}

.hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 800;
}

.hero p {
    color: white;
    font-size: 16px;
    max-width: 650px;
}

.hero-label {
    background: #e0b52c;
    color: #173c28;
    padding: 6px 12px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 800;
    width: fit-content;
    margin-bottom: 12px;
}

.section-title {
    color: #174b32;
    font-size: 21px;
    font-weight: 800;
    margin-top: 24px;
    margin-bottom: 12px;
    border-left: 5px solid #d6a629;
    padding-left: 12px;
}

.kpi {
    background: white;
    padding: 18px;
    border-radius: 9px;
    border: 1px solid #dce6dc;
    border-top: 4px solid #27734a;
    min-height: 112px;
    box-shadow: 0 2px 7px rgba(0,0,0,.04);
}

.kpi-label {
    color: #65766a;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
}

.kpi-value {
    color: #174b32;
    font-size: 26px;
    font-weight: 800;
    margin-top: 8px;
}

.gallery-card {
    background: white;
    border: 1px solid #dce6dc;
    padding: 12px;
    border-radius: 10px;
    height: 100%;
}

.gallery-title {
    color: #174b32;
    font-weight: 800;
    margin-top: 8px;
}

.footer {
    background: #123d2b;
    color: white;
    padding: 24px;
    text-align: center;
    border-radius: 8px;
    margin-top: 25px;
}

.stButton button {
    background: #17623d;
    color: white;
    border-radius: 5px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #dce6dc;
    padding: 12px;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================================
# HELPERS
# ==========================================================

def norm(value):
    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value).lower()
    )

def find_column(df, candidates):
    cols = {norm(c): c for c in df.columns}

    for candidate in candidates:
        if norm(candidate) in cols:
            return cols[norm(candidate)]

    for col in df.columns:
        for candidate in candidates:
            if norm(candidate) in norm(col):
                return col

    return None

def money(value):
    return "₹{:,.0f}".format(float(value))

def prepare_data(df, fallback_status):
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    district_col = find_column(
        df, ["district", "district name", "district_name"]
    )
    project_col = find_column(
        df, ["project", "project name", "work name",
             "name of work", "work description"]
    )
    status_col = find_column(
        df, ["status", "project status", "work status"]
    )
    amount_col = find_column(
        df, ["amount", "project cost", "sanctioned amount",
             "approved amount", "expenditure", "estimated cost"]
    )
    mp_col = find_column(
        df, ["MP name", "member name", "MP"]
    )
    constituency_col = find_column(
        df, ["constituency", "parliamentary constituency"]
    )
    category_col = find_column(
        df, ["category", "sector", "work category"]
    )

    df["District"] = (
        df[district_col].fillna("Unknown").astype(str).str.strip()
        if district_col else "Unknown"
    )

    df["Project"] = (
        df[project_col].fillna("Unnamed project").astype(str)
        if project_col else ["Project " + str(i+1) for i in range(len(df))]
    )

    df["Status"] = (
        df[status_col].fillna("Unknown").astype(str)
        if status_col else fallback_status
    )

    df["Amount"] = (
        pd.to_numeric(
            df[amount_col].astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False),
            errors="coerce"
        ).fillna(0)
        if amount_col else 0
    )

    df["MP"] = (
        df[mp_col].fillna("Not available").astype(str)
        if mp_col else "Not available"
    )

    df["Constituency"] = (
        df[constituency_col].fillna("Not available").astype(str)
        if constituency_col else "Not available"
    )

    df["Category"] = (
        df[category_col].fillna("Not classified").astype(str)
        if category_col else "Not classified"
    )

    return df

def group_status(value):
    s = str(value).lower()

    if any(x in s for x in ["complete", "finished"]):
        return "Completed"
    if any(x in s for x in ["progress", "ongoing"]):
        return "Ongoing"
    if any(x in s for x in ["pending", "not started", "awaiting"]):
        return "Pending"
    if any(x in s for x in ["cancel", "rejected"]):
        return "Cancelled"

    return str(value).title()

def kpi(label, value):
    st.markdown(f"""
    <div class="kpi">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.markdown("## 🏛️ KARNATAKA MPLADS")
st.sidebar.caption("Infrastructure Project Monitoring")
st.sidebar.divider()

st.sidebar.markdown("### Upload project data")

recommended_upload = st.sidebar.file_uploader(
    "Recommended projects CSV",
    type=["csv"]
)

sanctioned_upload = st.sidebar.file_uploader(
    "Sanctioned projects CSV",
    type=["csv"]
)

completed_upload = st.sidebar.file_uploader(
    "Completed projects CSV",
    type=["csv"]
)

st.sidebar.divider()
st.sidebar.markdown("### Website images")

emblem_upload = st.sidebar.file_uploader(
    "Karnataka emblem image",
    type=["png", "jpg", "jpeg"]
)

road_upload = st.sidebar.file_uploader(
    "Road construction photograph",
    type=["png", "jpg", "jpeg"]
)

bridge_upload = st.sidebar.file_uploader(
    "Bridge construction photograph",
    type=["png", "jpg", "jpeg"]
)

building_upload = st.sidebar.file_uploader(
    "Government building photograph",
    type=["png", "jpg", "jpeg"]
)

rural_upload = st.sidebar.file_uploader(
    "Rural infrastructure photograph",
    type=["png", "jpg", "jpeg"]
)

geo_upload = st.sidebar.file_uploader(
    "Karnataka district GeoJSON",
    type=["geojson", "json"]
)

# ==========================================================
# SAVE UPLOADED GALLERY PHOTOS
# ==========================================================

gallery_uploads = {
    "emblem": emblem_upload,
    "roads": road_upload,
    "bridges": bridge_upload,
    "buildings": building_upload,
    "rural": rural_upload
}

for name, uploaded in gallery_uploads.items():
    if uploaded is not None:
        extension = Path(uploaded.name).suffix.lower()
        if extension in [".png", ".jpg", ".jpeg"]:
            (ASSETS / f"{name}{extension}").write_bytes(uploaded.getvalue())

def local_image(name):
    for ext in [".png", ".jpg", ".jpeg"]:
        path = ASSETS / f"{name}{ext}"
        if path.exists():
            return str(path)
    return None

# ==========================================================
# LOAD CSV DATA
# ==========================================================

sources = [
    ("Recommended", recommended_upload, "mplads_recommended.csv"),
    ("Sanctioned", sanctioned_upload, "mplads_sanctioned.csv"),
    ("Completed", completed_upload, "mplads_completed.csv")
]

frames = []

for status, uploaded, filename in sources:
    try:
        if uploaded is not None:
            raw = pd.read_csv(uploaded)
            frames.append(prepare_data(raw, status))
        elif Path(filename).exists():
            raw = pd.read_csv(filename)
            frames.append(prepare_data(raw, status))
    except Exception as error:
        st.sidebar.error(f"{filename}: {error}")

if not frames:
    # Website still opens even before data is uploaded.
    data = pd.DataFrame(columns=[
        "District", "Project", "Status", "Amount",
        "MP", "Constituency", "Category"
    ])
else:
    data = pd.concat(frames, ignore_index=True)

if not data.empty:
    data["Status Group"] = data["Status"].apply(group_status)
else:
    data["Status Group"] = pd.Series(dtype=str)

# ==========================================================
# GOVERNMENT HEADER
# ==========================================================

st.markdown("""
<div class="gov-top">
    GOVERNMENT OF KARNATAKA • INFRASTRUCTURE PROJECT MONITORING
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1, 5])

with left:
    emblem = local_image("emblem")
    if emblem:
        st.image(emblem, width=95)
    else:
        st.image(EMBLEM_IMAGE, width=95)

with right:
    st.markdown("""
    <div style="padding-top:8px">
      <div class="gov-title">KARNATAKA MPLADS</div>
      <div class="gov-subtitle">
        Infrastructure Development & Project Monitoring Portal
      </div>
      <div class="gov-subtitle">
        ಕರ್ನಾಟಕ ಸರ್ಕಾರ • Karnataka Government
      </div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ==========================================================
# NAVIGATION
# ==========================================================

page = st.radio(
    "Main navigation",
    [
        "Home",
        "Project Dashboard",
        "District Intelligence",
        "Infrastructure Gallery",
        "Financial Analysis",
        "MP & Constituency",
        "Project Explorer",
        "Data Quality"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

# ==========================================================
# HOME PAGE
# ==========================================================

if page == "Home":

    st.markdown("""
    <div class="hero">
      <div class="hero-label">PUBLIC INFRASTRUCTURE MONITORING</div>
      <h1>Karnataka MPLADS Portal</h1>
      <p>
        Monitoring local area development projects, infrastructure
        works, financial progress and district-level implementation
        across Karnataka.
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Portal Services</div>',
        unsafe_allow_html=True
    )

    services = st.columns(4)

    service_items = [
        ("🏗️", "Project Monitoring", "Track project implementation"),
        ("🗺️", "District Reports", "Explore district performance"),
        ("💰", "Financial Analysis", "Review project expenditure"),
        ("📋", "Project Reports", "Search and download records")
    ]

    for col, item in zip(services, service_items):
        with col:
            st.markdown(f"""
            <div class="gallery-card">
              <h2>{item[0]}</h2>
              <div class="gallery-title">{item[1]}</div>
              <p>{item[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Infrastructure Development</div>',
        unsafe_allow_html=True
    )

    gallery = st.columns(4)

    home_gallery = [
        ("roads", "Road Development"),
        ("bridges", "Bridge Construction"),
        ("buildings", "Government Buildings"),
        ("rural", "Rural Infrastructure")
    ]

    for col, (name, title) in zip(gallery, home_gallery):
        with col:
            image_path = local_image(name)

            if image_path:
                st.image(image_path, use_container_width=True)
            else:
                st.markdown(
                    f"<div class='gallery-card'><h1>🏗️</h1>"
                    f"<div class='gallery-title'>{title}</div>"
                    "<p>Upload a photograph using the sidebar.</p></div>",
                    unsafe_allow_html=True
                )

            st.caption(title)

    st.markdown(
        '<div class="section-title">About This Portal</div>',
        unsafe_allow_html=True
    )

    st.write(
        "This academic prototype provides a unified interface for "
        "monitoring MPLADS-related project records, district performance, "
        "financial information and infrastructure implementation."
    )

    st.info(
        "The photographs are illustrative unless actual project "
        "photographs are uploaded. Project statistics are calculated "
        "from the supplied CSV datasets."
    )

# ==========================================================
# FILTERED DATA
# ==========================================================

else:

    st.markdown(
        '<div class="section-title">Project Monitoring Workspace</div>',
        unsafe_allow_html=True
    )

    if data.empty:
        st.warning(
            "No CSV data is available. Upload your project datasets "
            "using the sidebar or add the original CSV files to GitHub."
        )
        st.stop()

    district_list = sorted(data["District"].dropna().unique())

    selected_districts = st.multiselect(
        "Select districts",
        district_list,
        default=district_list
    )

    filtered = data[data["District"].isin(selected_districts)].copy()

    total = len(filtered)
    completed = (filtered["Status Group"] == "Completed").sum()
    ongoing = (filtered["Status Group"] == "Ongoing").sum()
    pending = (filtered["Status Group"] == "Pending").sum()
    amount = filtered["Amount"].sum()

    # ======================================================
    # PROJECT DASHBOARD
    # ======================================================

    if page == "Project Dashboard":

        st.markdown("### Executive Project Summary")

        a, b, c, d, e = st.columns(5)

        with a:
            kpi("Total Projects", f"{total:,}")
        with b:
            kpi("Completed", f"{completed:,}")
        with c:
            kpi("Ongoing", f"{ongoing:,}")
        with d:
            kpi("Pending", f"{pending:,}")
        with e:
            kpi("Project Value", money(amount))

        st.markdown("### Project Status Distribution")

        status_counts = (
            filtered["Status Group"]
            .value_counts()
            .reset_index()
        )
        status_counts.columns = ["Status", "Projects"]

        if not status_counts.empty:
            fig = px.pie(
                status_counts,
                names="Status",
                values="Projects",
                hole=.55,
                color_discrete_sequence=[
                    "#23754b", "#e0b52c", "#c65c48",
                    "#477da5", "#929b94"
                ]
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("### District Project Performance")

        district_summary = (
            filtered.groupby("District")
            .agg(
                Total=("Project", "count"),
                Completed=("Status Group",
                           lambda x: (x == "Completed").sum()),
                Pending=("Status Group",
                         lambda x: (x == "Pending").sum()),
                Amount=("Amount", "sum")
            )
            .reset_index()
        )

        district_summary["Completion Rate (%)"] = (
            district_summary["Completed"]
            / district_summary["Total"].replace(0, 1) * 100
        ).round(1)

        st.dataframe(
            district_summary,
            use_container_width=True,
            hide_index=True
        )

    # ======================================================
    # DISTRICT INTELLIGENCE
    # ======================================================

    elif page == "District Intelligence":

        st.markdown("### Karnataka District Map")

        district_summary = (
            filtered.groupby("District")
            .agg(
                Projects=("Project", "count"),
                Completed=("Status Group",
                           lambda x: (x == "Completed").sum()),
                Pending=("Status Group",
                         lambda x: (x == "Pending").sum()),
                Amount=("Amount", "sum")
            )
            .reset_index()
        )

        geojson = None

        if geo_upload is not None:
            try:
                geojson = json.load(geo_upload)
            except Exception as error:
                st.error(f"Invalid GeoJSON: {error}")

        elif Path("karnataka_districts.geojson").exists():
            try:
                with open(
                    "karnataka_districts.geojson",
                    encoding="utf-8"
                ) as file:
                    geojson = json.load(file)
            except Exception as error:
                st.error(f"Could not read GeoJSON: {error}")

        if geojson:

            features = geojson.get("features", [])

            if not features:
                st.error("GeoJSON contains no district features.")
            else:

                properties = features[0].get("properties", {})
                name_field = None

                candidates = [
                    "district", "district_name", "districtname",
                    "dtname", "name", "NAME_2", "DISTRICT"
                ]

                for candidate in candidates:
                    for prop in properties:
                        if norm(prop) == norm(candidate):
                            name_field = prop
                            break
                    if name_field:
                        break

                if not name_field:
                    st.error(
                        "District name field not found. "
                        f"Available properties: {list(properties.keys())}"
                    )
                else:

                    for feature in features:
                        props = feature["properties"]
                        props["map_key"] = norm(props.get(name_field, ""))

                    district_summary["map_key"] = (
                        district_summary["District"].apply(norm)
                    )

                    fig = px.choropleth(
                        district_summary,
                        geojson=geojson,
                        locations="map_key",
                        featureidkey="properties.map_key",
                        color="Projects",
                        hover_name="District",
                        hover_data=[
                            "Projects", "Completed",
                            "Pending", "Amount"
                        ],
                        color_continuous_scale=[
                            "#e5f2e8", "#9dcaaa",
                            "#4d9665", "#174b32"
                        ],
                        title="District-wise MPLADS Projects"
                    )

                    fig.update_geos(
                        fitbounds="locations",
                        visible=False
                    )
                    fig.update_layout(height=650)

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

        else:
            st.warning(
                "Upload karnataka_districts.geojson to display "
                "the interactive district map."
            )

        st.markdown("### District-wise Statistics")
        st.dataframe(
            district_summary,
            use_container_width=True,
            hide_index=True
        )

    # ======================================================
    # INFRASTRUCTURE GALLERY
    # ======================================================

    elif page == "Infrastructure Gallery":

        st.markdown("### Karnataka Infrastructure Gallery")

        gallery_items = [
            ("roads", "Road Development", "Road infrastructure"),
            ("bridges", "Bridge Construction", "Bridge infrastructure"),
            ("buildings", "Government Buildings", "Public buildings"),
            ("rural", "Rural Development", "Rural infrastructure")
        ]

        for start in range(0, len(gallery_items), 2):
            cols = st.columns(2)

            for col, item in zip(
                cols, gallery_items[start:start+2]
            ):
                name, title, description = item

                with col:
                    st.markdown(
                        f"<div class='gallery-card'>"
                        f"<div class='gallery-title'>{title}</div>"
                        f"<p>{description}</p></div>",
                        unsafe_allow_html=True
                    )

                    image_path = local_image(name)

                    if image_path:
                        st.image(
                            image_path,
                            use_container_width=True
                        )
                    else:
                        st.info(
                            f"Upload the {title} photograph "
                            "using the sidebar."
                        )

        st.markdown("### Add Project Photographs")

        st.write(
            "Upload actual project photographs through the sidebar. "
            "These can be used to build a verified project gallery."
        )

    # ======================================================
    # FINANCIAL ANALYSIS
    # ======================================================

    elif page == "Financial Analysis":

        st.markdown("### Financial Monitoring")

        f1, f2, f3 = st.columns(3)

        f1.metric("Total Project Value", money(amount))
        f2.metric(
            "Average Project Value",
            money(filtered["Amount"].mean() if total else 0)
        )
        f3.metric(
            "Projects with Amount",
            int((filtered["Amount"] > 0).sum())
        )

        financial = (
            filtered.groupby("District")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Amount", ascending=False)
        )

        fig = px.bar(
            financial,
            x="District",
            y="Amount",
            color="Amount",
            color_continuous_scale=["#b7d8c1", "#174b32"],
            title="District-wise Project Value"
        )

        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

        category = (
            filtered.groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category,
            names="Category",
            values="Amount",
            hole=.5,
            title="Sector-wise Project Value"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            financial,
            use_container_width=True,
            hide_index=True
        )

    # ======================================================
    # MP AND CONSTITUENCY
    # ======================================================

    elif page == "MP & Constituency":

        st.markdown("### MP-wise Project Analysis")

        mp_summary = (
            filtered.groupby("MP")
            .agg(
                Projects=("Project", "count"),
                Completed=("Status Group",
                           lambda x: (x == "Completed").sum()),
                Pending=("Status Group",
                         lambda x: (x == "Pending").sum()),
                Amount=("Amount", "sum")
            )
            .reset_index()
            .sort_values("Projects", ascending=False)
        )

        fig = px.bar(
            mp_summary.head(20),
            x="MP",
            y="Projects",
            color="Projects",
            title="MP-wise Project Distribution"
        )

        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            mp_summary,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Constituency-wise Analysis")

        constituency = (
            filtered.groupby("Constituency")
            .size()
            .reset_index(name="Projects")
            .sort_values("Projects", ascending=False)
        )

        st.dataframe(
            constituency,
            use_container_width=True,
            hide_index=True
        )

    # ======================================================
    # PROJECT EXPLORER
    # ======================================================

    elif page == "Project Explorer":

        st.markdown("### Search and Explore Projects")

        search = st.text_input(
            "Search by project, district, MP or constituency"
        )

        result = filtered.copy()

        if search:
            mask = result.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            result = result[mask]

        status_options = sorted(
            result["Status Group"].dropna().unique()
        )

        chosen_status = st.multiselect(
            "Filter project status",
            status_options,
            default=status_options
        )

        result = result[
            result["Status Group"].isin(chosen_status)
        ]

        st.write(f"Matching projects: {len(result)}")

        st.dataframe(
            result,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Project Report CSV",
            data=result.to_csv(index=False).encode("utf-8"),
            file_name="karnataka_mplads_report.csv",
            mime="text/csv"
        )

    # ======================================================
    # DATA QUALITY
    # ======================================================

    elif page == "Data Quality":

        st.markdown("### Dataset Quality Review")

        q1, q2, q3 = st.columns(3)

        q1.metric("Total Records", len(data))
        q2.metric(
            "Unknown District",
            int((data["District"].str.lower() == "unknown").sum())
        )
        q3.metric(
            "Missing or Zero Amount",
            int((data["Amount"] <= 0).sum())
        )

        st.markdown("### Dataset Preview")

        st.dataframe(
            data.head(200),
            use_container_width=True
        )

        st.markdown("### Available Fields")
        st.write(list(data.columns))

# ==========================================================
# FOOTER
# ==========================================================

st.markdown("""
<div class="footer">
    <h3 style="color:white">KARNATAKA MPLADS</h3>
    Infrastructure Development & Project Monitoring Portal
    <hr>
    Academic project prototype • Not an official government website
</div>
""", unsafe_allow_html=True)
