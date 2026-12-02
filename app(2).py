from __future__ import annotations
from pathlib import Path
import json, re, io, html, textwrap, base64
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent
KARNATAKA_MAP_B64 = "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"

st.set_page_config(page_title="Karnataka MPLADS | Development Intelligence", page_icon="🏛️", layout="wide", initial_sidebar_state="expanded")

# ---------------- PREMIUM IVORY / FOREST / CHAMPAGNE THEME ----------------
PALETTE = {"forest":"#092F26", "emerald":"#164E3D", "gold":"#D2AE62", "ivory":"#F5F1E7", "paper":"#FFFEFA", "red":"#A83232", "ink":"#1E3029", "muted":"#68766E", "line":"#E7E1D4"}
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
:root {{ color-scheme: light; }}
.stApp {{ background:{PALETTE['ivory']}; color:{PALETTE['ink']}; }}
.block-container {{ max-width:1540px; padding-top:1.1rem; padding-bottom:3rem; }}
[data-testid="stSidebar"] {{ background:linear-gradient(180deg,{PALETTE['forest']},{PALETTE['emerald']}); }}
[data-testid="stSidebar"] * {{ color:#F8F5EC !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] * {{ color:#17382C !important; }}
[data-testid="stSidebar"] .stRadio label {{ padding:4px 0; }}
.gov-top {{ background:linear-gradient(110deg,{PALETTE['forest']},#174D3A); border:1px solid #C6A75F; border-bottom:4px solid {PALETTE['gold']}; border-radius:18px; padding:18px 22px; color:white; box-shadow:0 9px 24px #092f2618; }}
.gov-top h1 {{ color:#fff; font-family:'Playfair Display',serif; font-size:clamp(23px,3vw,34px); margin:0; }}
.gov-top p {{ color:#E8E5D8; margin:4px 0 0; font-size:13px; }}
.kicker {{ color:#E4C77F; text-transform:uppercase; letter-spacing:2px; font-weight:800; font-size:10px; margin-bottom:5px; }}
.hero {{ min-height:190px; border-radius:0 0 18px 18px; padding:26px 30px; margin:0 0 20px; display:flex; flex-direction:column; justify-content:center; color:white; background:linear-gradient(110deg,#092F26,#164E3D); border:1px solid #D2AE62; border-top:0; box-shadow:0 10px 25px #092f2620; }}
.vidhana-photo img {{ border-radius:18px 18px 0 0; border:1px solid #D2AE62; display:block; }}
.hero h2 {{ color:#fff; font-family:'Playfair Display',serif; font-size:clamp(27px,4vw,42px); max-width:760px; margin:0 0 8px; }}
.hero p {{ color:#F4F1E8; max-width:720px; font-size:15px; }}
.hero-pill {{ display:inline-block; width:max-content; background:{PALETTE['gold']}; color:{PALETTE['forest']}; padding:6px 12px; border-radius:99px; font-weight:800; font-size:10px; letter-spacing:1.2px; margin-bottom:12px; }}
.section-title {{ color:{PALETTE['forest']}; font-family:'Playfair Display',serif; font-size:23px; font-weight:700; border-left:5px solid {PALETTE['gold']}; padding-left:12px; margin:25px 0 13px; }}
div[data-testid="stMetric"] {{ background:{PALETTE['paper']}; border:1px solid {PALETTE['line']}; border-radius:14px; padding:14px 16px; box-shadow:0 4px 14px #092f2608; }}
div[data-testid="stMetricLabel"] {{ color:{PALETTE['muted']}; font-weight:700; }}
div[data-testid="stMetricValue"] {{ color:{PALETTE['forest']}; font-weight:800; }}
[data-testid="stDataFrame"] {{ border:1px solid {PALETTE['line']}; border-radius:12px; }}
.stButton button, .stDownloadButton button {{ border-radius:10px; border:1px solid {PALETTE['gold']}; font-weight:700; }}
.stButton button[kind="primary"] {{ background:{PALETTE['forest']}; color:#fff; }}
.info-strip {{ background:#FFF9E9; border-left:4px solid {PALETTE['gold']}; padding:12px 15px; border-radius:8px; color:#66552F; font-size:12px; }}
.photo-caption {{ background:{PALETTE['paper']}; border:1px solid {PALETTE['line']}; padding:12px; border-radius:0 0 12px 12px; margin-top:-8px; }}
.small-muted {{ color:{PALETTE['muted']}; font-size:12px; }}
footer {{ visibility:hidden; }}
</style>
""", unsafe_allow_html=True)

# ---------------- UTILITIES ----------------
def norm_col(c): return re.sub(r"[^A-Z0-9]+", "_", str(c).strip().upper()).strip("_")
def clean_frame(d):
    d=d.copy(); d.columns=[norm_col(c) for c in d.columns]; return d
def find_col(d, names): return next((n for n in names if n in d.columns), None)
def numeric(s): return pd.to_numeric(s.astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce").fillna(0)
def textcol(d, col, default="Unknown"):
    if col and col in d: return d[col].fillna(default).astype(str).str.strip().replace("", default)
    return pd.Series(default, index=d.index, dtype="object")
def money(v):
    v=float(v or 0)
    if abs(v)>=1e7: return f"₹{v/1e7:,.2f} Cr"
    if abs(v)>=1e5: return f"₹{v/1e5:,.2f} L"
    return f"₹{v:,.0f}"
def section(t): st.markdown(f'<div class="section-title">{html.escape(t)}</div>', unsafe_allow_html=True)
def safe_unique(s): return sorted([str(x) for x in s.dropna().unique() if str(x).strip() and str(x).lower() not in ["nan","unknown"]])

ALIASES={
 "id":["WORK_RECOMMENDATION_DTL_ID","WORK_RECOMMENDATION_ID","PROJECT_ID","WORK_ID","ID"],
 "desc":["WORK_DESCRIPTION","WORK_NAME","PROJECT_DESCRIPTION","DESCRIPTION","NAME_OF_WORK"],
 "const":["CONSTITUENCY","PARLIAMENTARY_CONSTITUENCY","PC_NAME","LS_CONSTITUENCY"],
 "mp":["MP_NAME","MEMBER_NAME","HONOURABLE_MP","NAME_OF_MP"],
 "district":["DISTRICT","DISTRICT_NAME","DISTRICTNAME","WORK_DISTRICT","DISTRICT_NM"],
 "recommended":["RECOMMENDED_AMOUNT","RECOMMENDATION_AMOUNT","RECOMMENDED_COST","ESTIMATED_COST"],
 "sanctioned":["SANCTION_AMOUNT","SANCTIONED_AMOUNT","APPROVED_AMOUNT","SANCTIONED_COST"],
 "spent":["ACTUAL_AMOUNT","EXPENDITURE","AMOUNT_SPENT","EXPENDITURE_AMOUNT","UTILIZED_AMOUNT"],
 "date":["RECOMMENDATION_DATE","SANCTION_DATE","WORK_DATE","DATE"],
 "status":["WORK_STAGE","STATUS","WORK_STATUS","PROJECT_STATUS","STAGE"],
}

def read_upload_or_local(upload, filename):
    if upload is not None:
        try: return clean_frame(pd.read_csv(upload, low_memory=False))
        except Exception as e: st.error(f"Could not read {filename}: {e}"); return pd.DataFrame()
    p=BASE/filename
    if p.exists():
        try: return clean_frame(pd.read_csv(p, low_memory=False))
        except Exception as e: st.warning(f"Could not read {filename}: {e}")
    return pd.DataFrame()

def load_lifecycle(rec, san, com):
    pieces=[]
    for d, source in [(rec,"Recommended"),(san,"Sanctioned"),(com,"Completed")]:
        if not d.empty:
            x=d.copy(); x["_SOURCE_STAGE"]=source; pieces.append(x)
    if not pieces: return pd.DataFrame()
    raw=pd.concat(pieces, ignore_index=True, sort=False)
    idc=find_col(raw, ALIASES["id"])
    if idc:
        raw["_STAGE_RANK"]=raw["_SOURCE_STAGE"].map({"Recommended":1,"Sanctioned":2,"Completed":3}).fillna(0)
        # groupby.last selects the last non-null value in each column after
        # stage priority sorting, merging lifecycle exports without a slow Python loop.
        raw=raw.replace(r"^\s*$", pd.NA, regex=True)
        raw=raw.sort_values("_STAGE_RANK").groupby(idc, dropna=False, sort=False, as_index=False).last()
    return raw.reset_index(drop=True)

def stage_for_row(r):
    src=str(r.get("_SOURCE_STAGE", ""))
    if src in ["Completed","Sanctioned","Recommended"]: return src
    status=str(r.get("WORK_STAGE", r.get("STATUS", ""))).lower()
    if "complet" in status: return "Completed"
    if "sanction" in status or "approv" in status: return "Sanctioned"
    if status.strip(): return "In Progress / Pending"
    return "Unclassified"

# ---------------- SIDEBAR / DATA ----------------
st.sidebar.markdown("# 🏛️ Karnataka MPLADS")
st.sidebar.caption("Development intelligence & monitoring")
st.sidebar.markdown("---")
with st.sidebar.expander("Upload / update source datasets", expanded=False):
    up_rec=st.file_uploader("Recommended projects CSV", type=["csv"], key="up_rec")
    up_san=st.file_uploader("Sanctioned projects CSV", type=["csv"], key="up_san")
    up_com=st.file_uploader("Completed projects CSV", type=["csv"], key="up_com")
    up_geo=st.file_uploader("Karnataka district GeoJSON (optional)", type=["geojson","json"], key="up_geo")
    up_district_map=st.file_uploader("Verified project-to-district mapping CSV (optional)", type=["csv"], key="up_district_map")
    up_progress=st.file_uploader("Project progress log CSV (optional)", type=["csv"], key="up_progress")

rec=read_upload_or_local(up_rec,"mplads_recommended.csv")
san=read_upload_or_local(up_san,"mplads_sanctioned.csv")
com=read_upload_or_local(up_com,"mplads_completed.csv")
df=load_lifecycle(rec,san,com)
if not df.empty:
    # Optional verified mapping is how the current exports can be enriched with district names.
    mapping_df=pd.DataFrame()
    if up_district_map is not None:
        try: mapping_df=clean_frame(pd.read_csv(up_district_map, low_memory=False))
        except Exception as e: st.error(f"District mapping CSV could not be read: {e}")
    elif (BASE/"mplads_district_mapping.csv").exists():
        try: mapping_df=clean_frame(pd.read_csv(BASE/"mplads_district_mapping.csv", low_memory=False))
        except Exception: mapping_df=pd.DataFrame()
    if not mapping_df.empty:
        map_id=find_col(mapping_df, ALIASES["id"]); map_dist=find_col(mapping_df, ALIASES["district"]); source_id=find_col(df, ALIASES["id"])
        if map_id and map_dist and source_id:
            lookup=mapping_df[[map_id,map_dist]].copy()
            lookup=lookup.dropna(subset=[map_id])
            lookup=lookup[lookup[map_dist].notna() & lookup[map_dist].astype(str).str.strip().ne("")]
            lookup=lookup.drop_duplicates(subset=[map_id], keep="last")
            if not lookup.empty:
                lookup.columns=["_MAP_PROJECT_ID","_VERIFIED_DISTRICT"]
                df=df.merge(lookup, left_on=source_id, right_on="_MAP_PROJECT_ID", how="left")
                existing_dist=find_col(df, ALIASES["district"])
                if existing_dist:
                    df[existing_dist]=df[existing_dist].where(df[existing_dist].notna() & df[existing_dist].astype(str).str.strip().ne(""), df["_VERIFIED_DISTRICT"])
                else:
                    df["DISTRICT"] = df["_VERIFIED_DISTRICT"]
                df=df.drop(columns=[c for c in ["_MAP_PROJECT_ID","_VERIFIED_DISTRICT"] if c in df], errors="ignore")
        else:
            st.warning("District mapping CSV must contain WORK_RECOMMENDATION_DTL_ID and DISTRICT columns.")
if df.empty:
    st.markdown('<div class="gov-top"><div class="kicker">Government-inspired public dashboard</div><h1>Karnataka MPLADS Infrastructure Portal</h1><p>Upload your three MPLADS CSV files or add them beside app.py in your GitHub repository.</p></div>',unsafe_allow_html=True)
    st.warning("No project data is loaded. Keep mplads_recommended.csv, mplads_sanctioned.csv and mplads_completed.csv beside app.py.")
    st.stop()

idc=find_col(df,ALIASES["id"]); desc_c=find_col(df,ALIASES["desc"]); con_c=find_col(df,ALIASES["const"]); mp_c=find_col(df,ALIASES["mp"]); dist_c=find_col(df,ALIASES["district"])
rec_c=find_col(df,ALIASES["recommended"]); san_c=find_col(df,ALIASES["sanctioned"]); spent_c=find_col(df,ALIASES["spent"]); date_c=find_col(df,ALIASES["date"]); status_c=find_col(df,ALIASES["status"])
df["PROJECT_STAGE_DISPLAY"]=[stage_for_row(r) for _,r in df.iterrows()]
df["RECOMMENDED_VALUE"]=numeric(df[rec_c]) if rec_c else 0
df["SANCTIONED_VALUE"]=numeric(df[san_c]) if san_c else 0
df["SPENT_VALUE"]=numeric(df[spent_c]) if spent_c else 0
df["CONSTITUENCY_DISPLAY"]=textcol(df,con_c)
df["MP_DISPLAY"]=textcol(df,mp_c)
df["DISTRICT_DISPLAY"]=textcol(df,dist_c)
df["DESCRIPTION_DISPLAY"]=textcol(df,desc_c,"Description unavailable")
df["PROJECT_ID_DISPLAY"]=textcol(df,idc,"No ID")

# Risk engine: adapt source exports to the risk-engine interface while retaining original columns.
try:
    from risk_engine import run_risk_engine
    risk_input=df.copy()
    risk_input["PROJECT_STAGE"]=df["PROJECT_STAGE_DISPLAY"]
    risk_input["IS_COMPLETED"]=df["PROJECT_STAGE_DISPLAY"].eq("Completed")
    if "ACTUAL_AMOUNT" not in risk_input: risk_input["ACTUAL_AMOUNT"]=df["SPENT_VALUE"]
    risk_df=run_risk_engine(risk_input)
    for c in ["RISK_SCORE","RISK_LEVEL","RISK_EVIDENCE","ML_ANOMALY_SCORE","ML_ANOMALY_FLAG"]:
        df[c]=risk_df[c].values if c in risk_df else None
    ml_available=bool(risk_df.attrs.get("ml_model_used",False))
except Exception as e:
    df["RISK_SCORE"]=0; df["RISK_LEVEL"]="Not assessed"; df["RISK_EVIDENCE"]="Risk engine unavailable"
    ml_available=False; st.sidebar.warning(f"Risk engine could not run: {e}")

# Global filters
st.sidebar.markdown("---")
st.sidebar.subheader("Dashboard filters")
district_values=safe_unique(df["DISTRICT_DISPLAY"])
selected_district=st.sidebar.selectbox("District",["All districts"]+district_values)
stage_values=safe_unique(df["PROJECT_STAGE_DISPLAY"])
selected_stage=st.sidebar.selectbox("Lifecycle stage",["All stages"]+stage_values)
search=st.sidebar.text_input("Search project, MP or constituency")
filtered=df.copy()
if selected_district!="All districts": filtered=filtered[filtered["DISTRICT_DISPLAY"]==selected_district]
if selected_stage!="All stages": filtered=filtered[filtered["PROJECT_STAGE_DISPLAY"]==selected_stage]
if search:
    mask=pd.Series(False,index=filtered.index)
    for c in [idc,desc_c,con_c,mp_c]:
        if c: mask |= filtered[c].astype(str).str.contains(search,case=False,na=False)
    filtered=filtered[mask]

# Official-style Karnataka identity header (prototype, not a government website)
identity_left, identity_mid, identity_right = st.columns([1.15, 6, 1.15], vertical_alignment="center")
with identity_left:
    try:
        st.image("https://commons.wikimedia.org/wiki/Special:FilePath/Seal_of_Karnataka.svg", width=82)
    except Exception:
        st.markdown("### ಕರ್ನಾಟಕ")
with identity_mid:
    st.markdown("""
    <div style="text-align:center;padding:10px 0 10px">
      <div style="font-size:clamp(13px,1.5vw,17px);letter-spacing:2.2px;font-weight:900;color:#A83232;margin-bottom:5px">GOVERNMENT OF KARNATAKA</div>
      <div style="font-family:'Playfair Display',Georgia,serif;font-size:clamp(23px,3vw,35px);font-weight:800;color:#092F26;line-height:1.12">PUBLIC WORKS DEPARTMENT</div>
      <div style="font-size:11px;letter-spacing:1.25px;color:#68766E;font-weight:800;margin-top:7px">MPLADS PROJECT MONITORING & INFRASTRUCTURE INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)
with identity_right:
    # Small yellow-and-red Karnataka silhouette, embedded directly in app.py.
    map_bytes = base64.b64decode(KARNATAKA_MAP_B64)
    st.image(io.BytesIO(map_bytes), width=70)
    st.caption("KARNATAKA")

st.markdown('''<div class="gov-top"><div class="kicker">Karnataka • Public Works • Infrastructure monitoring</div><h1>Karnataka MPLADS Infrastructure Development & Monitoring Portal</h1><p>Project lifecycle · District intelligence · Financial monitoring · Explainable risk screening</p></div>''',unsafe_allow_html=True)
st.caption(f"Displaying {len(filtered):,} of {len(df):,} deduplicated project records · Source files: {sum(not x.empty for x in [rec,san,com])}/3")

# Sidebar nav
pages=["Executive Overview","Karnataka District Map","Project Lifecycle","Financial Intelligence","MP & Constituency","AI Investigation & Delays","Project Explorer","Infrastructure Gallery","Project Evidence & Progress","Reports Centre","Citizen Feedback","Data Quality & Assistant"]
page=st.sidebar.radio("PORTAL MODULES",pages,index=0)

# Core totals from deduplicated lifecycle records
stage_counts=filtered["PROJECT_STAGE_DISPLAY"].value_counts()
total=len(filtered); n_rec=int((filtered.PROJECT_STAGE_DISPLAY=="Recommended").sum()); n_san=int((filtered.PROJECT_STAGE_DISPLAY=="Sanctioned").sum()); n_com=int((filtered.PROJECT_STAGE_DISPLAY=="Completed").sum())
rec_total=filtered.RECOMMENDED_VALUE.sum(); san_total=filtered.SANCTIONED_VALUE.sum(); spent_total=filtered.SPENT_VALUE.sum()
util=spent_total/san_total*100 if san_total>0 else None

# ---------------- EXECUTIVE OVERVIEW ----------------
if page=="Executive Overview":
    # Prominent real photograph of Vidhana Soudha, Bengaluru.
    vidhana_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/0/01/Vidhana_Soudha%2C_Bengaluru.jpg/1280px-Vidhana_Soudha%2C_Bengaluru.jpg"
    st.image(vidhana_url, use_container_width=True, caption="Vidhana Soudha, Bengaluru — seat of the Karnataka Legislature")
    st.markdown('''<div class="hero"><span class="hero-pill">GOVERNMENT OF KARNATAKA · MPLADS MONITOR</span><h2>Karnataka’s development, progress and public infrastructure</h2><p>Track project recommendations, sanctions, completion and financial progress across Karnataka through one development monitoring dashboard.</p><small style="color:#f1dfb4;font-weight:600">Vidhana Soudha, Bengaluru · State Legislature of Karnataka</small></div>''',unsafe_allow_html=True)
    st.caption("Vidhana Soudha photograph by Quantumtunneling / Wikimedia Commons · CC BY-SA 4.0.")
    section("State leadership & department")
    leader1, leader2 = st.columns(2, gap="large")
    with leader1:
        st.markdown("""
        <div style="width:100%;height:330px;overflow:hidden;border-radius:14px;border:1px solid #D7C79D;background:#F4F0E7">
          <img src="https://bbmpeaasthi.karnataka.gov.in/Assets/CM.jpeg" alt="Chief Minister portrait"
          style="width:100%;height:100%;object-fit:cover;object-position:top center;display:block">
        </div>
        """, unsafe_allow_html=True)
        st.markdown("**Shri D. K. Shivakumar**")
        st.caption("Hon’ble Chief Minister of Karnataka")
    with leader2:
        st.markdown("""
        <div style="width:100%;height:330px;overflow:hidden;border-radius:14px;border:1px solid #D7C79D;background:#F4F0E7">
          <img src="https://www.donate.maheshfoundation.co/images/Satish%20Jarkiholi.png" alt="PWD Minister portrait"
          style="width:100%;height:100%;object-fit:cover;object-position:top center;display:block">
        </div>
        """, unsafe_allow_html=True)
        st.markdown("**Shri Satish L. Jarkiholi**")
        st.caption("Hon’ble Minister for Public Works Department (PWD), Karnataka")
    st.markdown('<div class="info-strip">Leadership portraits are reference images from publicly accessible sources. This is an independent academic/demo monitoring prototype, not an official Government of Karnataka or KPWD website. MPLADS is a Government of India scheme; PWD may be an implementing agency for eligible works.</div>', unsafe_allow_html=True)
    section("Executive snapshot")
    a,b,c,d=st.columns(4); a.metric("Unique project records",f"{total:,}"); b.metric("Recommended",f"{n_rec:,}"); c.metric("Sanctioned",f"{n_san:,}"); d.metric("Completed",f"{n_com:,}")
    e,f,g,h=st.columns(4); e.metric("Recommended value",money(rec_total)); f.metric("Sanctioned value",money(san_total)); g.metric("Recorded expenditure",money(spent_total)); h.metric("Recorded utilisation",f"{util:.1f}%" if util is not None else "Not available")
    section("Project lifecycle and constituency distribution")
    left,right=st.columns(2)
    with left:
        s=filtered.PROJECT_STAGE_DISPLAY.value_counts().rename_axis("Stage").reset_index(name="Projects")
        fig=px.pie(s,names="Stage",values="Projects",hole=.62,color_discrete_sequence=[PALETTE['forest'],PALETTE['gold'],"#8BAF9B",PALETTE['red'],"#B9B5A9"])
        fig.update_layout(title="Lifecycle distribution",paper_bgcolor=PALETTE['paper'],plot_bgcolor=PALETTE['paper'],legend_title="Stage")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        top=filtered.CONSTITUENCY_DISPLAY.value_counts().head(12).rename_axis("Constituency").reset_index(name="Projects")
        fig=px.bar(top,x="Projects",y="Constituency",orientation="h",color="Projects",color_continuous_scale=[[0,"#C8D8CE"],[1,PALETTE['forest']]])
        fig.update_layout(title="Top constituencies by project records",yaxis={"categoryorder":"total ascending"},paper_bgcolor=PALETTE['paper'],plot_bgcolor=PALETTE['paper'])
        st.plotly_chart(fig,use_container_width=True)
    section("Infrastructure across Karnataka")
    st.caption("Illustrative infrastructure photographs for the dashboard design. They are not evidence of specific MPLADS-funded works.")
    infrastructure_photos = [
        ("Road construction & connectivity", "Road development and improved village-to-town access", "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1200"),
        ("Bridges & transport links", "Bridge structures and public connectivity", "https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=1200"),
        ("Public buildings", "Government and community infrastructure", "https://images.unsplash.com/photo-1487958449943-2429e8be8625?w=1200"),
        ("Rural development works", "Construction activity and rural infrastructure", "https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=1200"),
        ("Urban infrastructure", "Public spaces and civic infrastructure improvements", "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200"),
        ("Road paving & resurfacing", "Road surfacing, asphalt and maintenance works", "https://images.unsplash.com/photo-1519003722824-194d4455a60c?w=1200"),
        ("Bridge deck construction", "Bridge girders, concrete piers and structural works", "https://jayroopinfra.com/modern-bridge-construction-background.jpg"),
        ("School & public facilities", "Community facilities and public-use buildings", "https://images.unsplash.com/photo-1590579491624-f98f36d4c763?w=1200"),
        ("Site development & civic works", "Roadside drainage and civic infrastructure works", "https://media.newindianexpress.com/newindianexpress/2024-10-19/l4b1amde/1_1_drain2_1910cbe_3.jpg?auto=format%2Ccompress&enlarge=true&fit=max&h=675&w=1200"),
    ]
    photo_cols = st.columns(3)
    for idx, (photo_title, photo_desc, photo_url) in enumerate(infrastructure_photos):
        with photo_cols[idx % 3]:
            st.image(photo_url, use_container_width=True)
            st.markdown(f"**{photo_title}**")
            st.caption(photo_desc)
    st.markdown('<div class="info-strip">These are illustrative reference images, not verified photographs of named MPLADS projects. Upload actual site photographs in Project Evidence & Progress.</div>', unsafe_allow_html=True)
    section("AI review snapshot")
    r1,r2,r3=st.columns(3); r1.metric("High-priority review flags",int((filtered.RISK_LEVEL=="High").sum())); r2.metric("Medium-priority flags",int((filtered.RISK_LEVEL=="Medium").sum())); r3.metric("ML model", "Isolation Forest active" if ml_available else "Rule-based checks")
    st.caption("Risk scores are prioritisation signals only; they do not prove fraud, misconduct or poor implementation.")

# ---------------- DISTRICT MAP ----------------
elif page=="Karnataka District Map":
    section("Karnataka district intelligence map")
    st.write("Explore district boundaries and project totals. The uploaded MPLADS source exports currently do not contain a district column, so the map will not invent district-level project counts.")
    geo=None
    if up_geo is not None:
        try: geo=json.load(up_geo)
        except Exception as e: st.error(f"GeoJSON could not be read: {e}")
    if geo is None:
        # Try a public Karnataka district boundary GeoJSON. Upload a local verified file if outbound access is blocked.
        try:
            import requests
            @st.cache_data(ttl=86400,show_spinner=False)
            def fetch_geo():
                urls=["https://raw.githubusercontent.com/civictech-India/INDIA-GEO-JSON-Datasets/main/Karnataka_District_Boundary.json","https://raw.githubusercontent.com/datta07/INDIAN-SHAPEFILES/master/STATES/KARNATAKA/KARNATAKA_DISTRICTS.geojson"]
                for u in urls:
                    try:
                        rr=requests.get(u,timeout=15); rr.raise_for_status(); data=rr.json()
                        if data.get("features"): return data
                    except Exception: continue
                return None
            geo=fetch_geo()
        except Exception: geo=None
    if geo and geo.get("features"):
        first=geo["features"][0].get("properties",{})
        props=list(first.keys())
        name_prop=st.selectbox("District name field in boundary file",props,index=0 if props else None) if props else None
        if name_prop:
            boundary_names=[str(f.get("properties",{}).get(name_prop,"")) for f in geo["features"]]
            if dist_c:
                sums=filtered.groupby("DISTRICT_DISPLAY").size().to_dict()
                mapdf=pd.DataFrame({"District":boundary_names})
                mapdf["Projects"]=[sums.get(n,0) for n in boundary_names]
                mapdf["Data status"]=["Matched" if n in sums else "No project match" for n in boundary_names]
                fig=px.choropleth(mapdf,geojson=geo,locations="District",featureidkey=f"properties.{name_prop}",color="Projects",hover_name="District",hover_data=["Projects","Data status"],color_continuous_scale=[[0,"#F0E8D5"],[.5,"#A8BFAE"],[1,PALETTE['forest']]])
                fig.update_geos(fitbounds="locations",visible=False); fig.update_layout(height=680,margin=dict(l=0,r=0,t=20,b=0),paper_bgcolor=PALETTE['ivory'])
                st.plotly_chart(fig,use_container_width=True)
            else:
                mapdf=pd.DataFrame({"District":boundary_names,"Boundary available":[1]*len(boundary_names)})
                fig=px.choropleth(mapdf,geojson=geo,locations="District",featureidkey=f"properties.{name_prop}",color="Boundary available",hover_name="District",color_discrete_sequence=[PALETTE['emerald']])
                fig.update_geos(fitbounds="locations",visible=False); fig.update_layout(height=680,margin=dict(l=0,r=0,t=20,b=0),showlegend=False,paper_bgcolor=PALETTE['ivory'])
                st.plotly_chart(fig,use_container_width=True)
                st.warning("Your three source CSVs do not have a DISTRICT / DISTRICT_NAME column. This is a boundary map only; project counts cannot be assigned to districts until verified district data is added.")
    else:
        st.error("Could not load district boundaries automatically. Upload a Karnataka district GeoJSON file using the sidebar uploader.")
    st.markdown("**Boundary data reference:** civictech-India India Geo-JSON Datasets / Karnataka district boundary file. Confirm boundary vintage and attribution before formal publication.")
    if not dist_c and idc:
        mapping_template=pd.DataFrame({idc:df[idc].dropna().drop_duplicates().astype(str), "DISTRICT":""})
        st.download_button("Download project-to-district mapping template", mapping_template.to_csv(index=False).encode(), "mplads_district_mapping.csv", "text/csv")
        st.caption("Fill the DISTRICT column using verified project records, then upload the completed mapping CSV in the sidebar. Do not infer district names from constituency names.")
    if dist_c:
        st.dataframe(filtered.groupby("DISTRICT_DISPLAY").size().rename("Projects").reset_index(),use_container_width=True)

# ---------------- PROJECT LIFECYCLE ----------------
elif page=="Project Lifecycle":
    section("Recommended → Sanctioned → Completed")
    st.caption("The three lifecycle CSV exports are merged using the project recommendation ID where available to avoid double-counting repeated lifecycle records.")
    a,b,c=st.columns(3); a.metric("Recommended",f"{n_rec:,}",money(rec_total)); b.metric("Sanctioned",f"{n_san:,}",money(san_total)); c.metric("Completed",f"{n_com:,}",money(spent_total))
    st.plotly_chart(px.funnel(pd.DataFrame({"Stage":["Recommended","Sanctioned","Completed"],"Projects":[n_rec,n_san,n_com]}),x="Projects",y="Stage",title="Lifecycle funnel",color="Stage",color_discrete_sequence=[PALETTE['emerald'],PALETTE['gold'],"#8BAF9B"]),use_container_width=True)
    if status_c:
        st.plotly_chart(px.bar(filtered[status_c].fillna("Not specified").value_counts().rename_axis("Work stage").reset_index(name="Records"),x="Records",y="Work stage",orientation="h",title="Reported work-stage breakdown",color="Records",color_continuous_scale=[[0,"#D9E3D9"],[1,PALETTE['forest']]]),use_container_width=True)
    st.dataframe(filtered[[c for c in [idc,desc_c,con_c,mp_c,status_c,"PROJECT_STAGE_DISPLAY"] if c]],use_container_width=True,hide_index=True)

# ---------------- FINANCIAL INTELLIGENCE ----------------
elif page=="Financial Intelligence":
    section("Financial intelligence")
    a,b,c,d=st.columns(4); a.metric("Recommended",money(filtered.RECOMMENDED_VALUE.sum())); b.metric("Sanctioned",money(filtered.SANCTIONED_VALUE.sum())); c.metric("Recorded expenditure",money(filtered.SPENT_VALUE.sum())); d.metric("Recorded utilisation",f"{util:.1f}%" if util is not None else "Not available")
    st.caption("Amounts are summed from the matching lifecycle records after project-ID deduplication. Missing values are treated as zero for aggregation, not as proof of zero expenditure.")
    fin=pd.DataFrame({"Stage":["Recommended","Sanctioned","Recorded expenditure"],"Amount (₹)": [filtered.RECOMMENDED_VALUE.sum(),filtered.SANCTIONED_VALUE.sum(),filtered.SPENT_VALUE.sum()]})
    st.plotly_chart(px.bar(fin,x="Stage",y="Amount (₹)",color="Stage",color_discrete_sequence=[PALETTE['forest'],PALETTE['gold'],"#8BAF9B"],title="Financial lifecycle comparison"),use_container_width=True)
    if con_c:
        by=filtered.groupby("CONSTITUENCY_DISPLAY").agg(Projects=("PROJECT_STAGE_DISPLAY","size"),Recommended=("RECOMMENDED_VALUE","sum"),Sanctioned=("SANCTIONED_VALUE","sum"),Expenditure=("SPENT_VALUE","sum")).reset_index().sort_values("Sanctioned",ascending=False)
        st.plotly_chart(px.bar(by.head(15),x="CONSTITUENCY_DISPLAY",y="Sanctioned",color="Sanctioned",title="Top constituencies by recorded sanctioned amount",color_continuous_scale=[[0,"#D9E3D9"],[1,PALETTE['forest']]]),use_container_width=True)
        st.dataframe(by,use_container_width=True,hide_index=True)
    st.download_button("Download financial summary CSV",fin.to_csv(index=False).encode(),"mplads_financial_summary.csv","text/csv")

# ---------------- MP & CONSTITUENCY ----------------
elif page=="MP & Constituency":
    section("MP and constituency analysis")
    if mp_c:
        mp=filtered.groupby("MP_DISPLAY").agg(Projects=("PROJECT_STAGE_DISPLAY","size"),Recommended=("RECOMMENDED_VALUE","sum"),Sanctioned=("SANCTIONED_VALUE","sum"),Expenditure=("SPENT_VALUE","sum")).reset_index().sort_values("Projects",ascending=False)
        st.plotly_chart(px.bar(mp.head(20),x="Projects",y="MP_DISPLAY",orientation="h",title="MP-wise project records",color="Projects",color_continuous_scale=[[0,"#D9E3D9"],[1,PALETTE['forest']]]),use_container_width=True)
        st.dataframe(mp,use_container_width=True,hide_index=True)
    if con_c:
        co=filtered.groupby("CONSTITUENCY_DISPLAY").agg(Projects=("PROJECT_STAGE_DISPLAY","size"),Completed=("PROJECT_STAGE_DISPLAY",lambda s:(s=="Completed").sum()),Sanctioned=("PROJECT_STAGE_DISPLAY",lambda s:(s=="Sanctioned").sum()),Recommended=("PROJECT_STAGE_DISPLAY",lambda s:(s=="Recommended").sum())).reset_index().sort_values("Projects",ascending=False)
        st.plotly_chart(px.bar(co.head(20),x="Projects",y="CONSTITUENCY_DISPLAY",orientation="h",title="Constituency-wise project records",color="Projects",color_continuous_scale=[[0,"#D9E3D9"],[1,PALETTE['forest']]]),use_container_width=True)
        st.dataframe(co,use_container_width=True,hide_index=True)
    if not mp_c and not con_c: st.warning("MP_NAME and CONSTITUENCY columns were not found in the uploaded data.")

# ---------------- AI INVESTIGATION & DELAYS ----------------
elif page=="AI Investigation & Delays":
    section("Explainable AI investigation & delay screening")
    high=filtered[filtered.RISK_LEVEL=="High"]; med=filtered[filtered.RISK_LEVEL=="Medium"]
    a,b,c=st.columns(3); a.metric("High-priority cases",len(high)); b.metric("Medium-priority cases",len(med)); c.metric("Isolation Forest", "Enabled" if ml_available else "Not enabled (rules only)")
    st.info("These are automated screening indicators to prioritise manual review. They are not findings of fraud, corruption or wrongdoing.")
    st.subheader("Risk distribution")
    st.plotly_chart(px.histogram(filtered,x="RISK_LEVEL",color="RISK_LEVEL",category_orders={"RISK_LEVEL":["High","Medium","Low","Not assessed"]},color_discrete_map={"High":PALETTE['red'],"Medium":PALETTE['gold'],"Low":PALETTE['emerald']},title="Project risk screening levels"),use_container_width=True)
    st.subheader("Highest-priority records")
    risk_cols=[c for c in [idc,desc_c,con_c,mp_c,"PROJECT_STAGE_DISPLAY","RISK_SCORE","RISK_LEVEL","RISK_EVIDENCE"] if c]
    st.dataframe(filtered.sort_values("RISK_SCORE",ascending=False)[risk_cols].head(250),use_container_width=True,hide_index=True)
    # Long-pending screen based on recommendation/sanction date and non-completed stage
    if date_c:
        dates=pd.to_datetime(filtered[date_c],errors="coerce",dayfirst=True)
        filtered2=filtered.copy(); filtered2["RECORD_AGE_DAYS"]=(pd.Timestamp.today().normalize()-dates).dt.days
        pending=filtered2[(filtered2.PROJECT_STAGE_DISPLAY!="Completed") & (filtered2.RECORD_AGE_DAYS>365)]
        st.subheader("Older-than-one-year non-completed records")
        st.metric("Records requiring date/status review",len(pending))
        st.dataframe(pending[[c for c in [idc,desc_c,con_c,mp_c,date_c,"PROJECT_STAGE_DISPLAY","RECORD_AGE_DAYS"] if c]].head(300),use_container_width=True,hide_index=True)
    st.download_button("Download risk review register",filtered.sort_values("RISK_SCORE",ascending=False).to_csv(index=False).encode(),"mplads_risk_review_register.csv","text/csv")

# ---------------- PROJECT EXPLORER ----------------
elif page=="Project Explorer":
    section("Project explorer")
    q=st.text_input("Search by project ID, description, MP or constituency",key="explorer_q")
    view=filtered.copy()
    if q:
        mask=pd.Series(False,index=view.index)
        for c in [idc,desc_c,con_c,mp_c]:
            if c: mask |= view[c].astype(str).str.contains(q,case=False,na=False)
        view=view[mask]
    stage_options=["All"]+safe_unique(view.PROJECT_STAGE_DISPLAY)
    stg=st.selectbox("Lifecycle stage",stage_options,key="explorer_stage")
    if stg!="All": view=view[view.PROJECT_STAGE_DISPLAY==stg]
    st.write(f"**{len(view):,} matching records**")
    st.dataframe(view,use_container_width=True,hide_index=True)
    st.download_button("Download filtered project register (CSV)",view.to_csv(index=False).encode("utf-8"),"mplads_project_register.csv","text/csv")
    if idc:
        ids=view[idc].dropna().astype(str).unique().tolist()
        if ids:
            chosen=st.selectbox("Open a project record",ids,key="project_detail_id")
            row=view[view[idc].astype(str)==chosen].iloc[0]
            with st.expander("Project detail",expanded=True):
                for col in view.columns:
                    val=row[col]
                    if pd.notna(val): st.write(f"**{col.replace('_',' ').title()}:** {val}")

# ---------------- INFRASTRUCTURE GALLERY ----------------
elif page=="Infrastructure Gallery":
    section("Infrastructure development gallery")
    photos=[
      ("Road construction & highways","Road building, resurfacing and improved village connectivity","https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1400"),
      ("Bridges & public connectivity","Bridge structures and transport links","https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=1400"),
      ("Government & community buildings","Public buildings and community facilities","https://images.unsplash.com/photo-1487958449943-2429e8be8625?w=1400"),
      ("Rural infrastructure works","Construction activity and rural development","https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=1400"),
      ("Urban infrastructure","Civic buildings and urban development","https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1400"),
      ("Road paving & resurfacing","Asphalt surfacing and road maintenance","https://images.unsplash.com/photo-1519003722824-194d4455a60c?w=1400"),
      ("Bridge deck construction","Bridge construction and structural works","https://jayroopinfra.com/modern-bridge-construction-background.jpg"),
      ("Schools & public facilities","Community-use buildings and public facilities","https://images.unsplash.com/photo-1590579491624-f98f36d4c763?w=1400"),
      ("Site development & civic works","Drainage and civic infrastructure construction","https://media.newindianexpress.com/newindianexpress/2024-10-19/l4b1amde/1_1_drain2_1910cbe_3.jpg?auto=format%2Ccompress&enlarge=true&fit=max&h=675&w=1200"),
    ]
    for i in range(0,len(photos),3):
        cols=st.columns(3)
        for col,item in zip(cols,photos[i:i+3]):
            with col:
                st.image(item[2],use_container_width=True)
                st.subheader(item[0]); st.caption(item[1])
    st.markdown('<div class="info-strip">Gallery photographs are illustrative stock/reference images. They must not be presented as verified images of named MPLADS works. Upload project-specific evidence in the next module.</div>',unsafe_allow_html=True)

# ---------------- PROJECT EVIDENCE & PROGRESS ----------------
elif page=="Project Evidence & Progress":
    section("Project evidence, progress and photo comparison")
    st.write("Attach project-specific photographs and progress information for demonstration or local review. Streamlit Community Cloud does not provide permanent storage for ordinary session uploads.")
    project_ids=filtered[idc].dropna().astype(str).unique().tolist() if idc else []
    selected=st.selectbox("Select project",project_ids) if project_ids else "Manual project entry"
    pcol1,pcol2=st.columns(2)
    with pcol1:
        before=st.file_uploader("Before / initial-condition photograph",type=["jpg","jpeg","png"],key="before_photo")
    with pcol2:
        after=st.file_uploader("After / current-progress photograph",type=["jpg","jpeg","png"],key="after_photo")
    if before: st.image(before,caption="Before / initial condition",use_container_width=True)
    if after: st.image(after,caption="After / current progress",use_container_width=True)
    st.subheader("Progress update")
    update_date=st.date_input("Update date")
    progress_pct=st.slider("Reported physical progress (%)",0,100,0)
    update_text=st.text_area("Progress note / site observation")
    if st.button("Prepare progress record",type="primary"):
        record=pd.DataFrame([{"PROJECT_ID":selected,"UPDATE_DATE":str(update_date),"REPORTED_PROGRESS_PERCENT":progress_pct,"PROGRESS_NOTE":update_text}])
        st.success("Progress record prepared for download. This does not save permanently to the government source dataset.")
        st.download_button("Download progress record CSV",record.to_csv(index=False).encode(),"mplads_progress_update.csv","text/csv")
    if up_progress is not None:
        try:
            plog=clean_frame(pd.read_csv(up_progress,low_memory=False)); st.subheader("Uploaded progress log"); st.dataframe(plog,use_container_width=True)
        except Exception as e: st.error(f"Progress log could not be read: {e}")
    st.caption("GPS verification is not available in your current CSV exports: no verified latitude/longitude fields were found. Do not infer project coordinates from district or constituency names.")

# ---------------- REPORTS CENTRE ----------------
elif page=="Reports Centre":
    section("Reports centre")
    st.write("Generate downloadable working registers and summary reports from the currently filtered dataset.")
    summaries=pd.DataFrame([
      {"Indicator":"Unique project records","Value":total},
      {"Indicator":"Recommended projects","Value":n_rec},
      {"Indicator":"Sanctioned projects","Value":n_san},
      {"Indicator":"Completed projects","Value":n_com},
      {"Indicator":"Recommended amount (₹)","Value":rec_total},
      {"Indicator":"Sanctioned amount (₹)","Value":san_total},
      {"Indicator":"Recorded expenditure (₹)","Value":spent_total},
      {"Indicator":"High-risk review flags","Value":int((filtered.RISK_LEVEL=="High").sum())},
    ])
    st.dataframe(summaries,use_container_width=True,hide_index=True)
    st.download_button("Download executive summary CSV",summaries.to_csv(index=False).encode(),"mplads_executive_summary.csv","text/csv")
    st.download_button("Download full filtered project register",filtered.to_csv(index=False).encode(),"mplads_full_filtered_register.csv","text/csv")
    st.download_button("Download risk review register",filtered.sort_values("RISK_SCORE",ascending=False).to_csv(index=False).encode(),"mplads_risk_register.csv","text/csv")
    st.caption("This version provides CSV reports. A signed or officially certified government report is not generated.")

# ---------------- CITIZEN FEEDBACK ----------------
elif page=="Citizen Feedback":
    section("Citizen feedback & observations")
    st.write("Demonstration feedback form. Submissions can be downloaded during this session; no permanent database or public complaint workflow is configured.")
    with st.form("feedback_form"):
        project_ref=st.text_input("Project ID / reference (optional)")
        category=st.selectbox("Feedback category",["Project progress","Quality observation","Accessibility","Public utility","Other"])
        message=st.text_area("Feedback / observation",height=120)
        anonymous=st.checkbox("Submit without a name",value=True)
        submit=st.form_submit_button("Prepare feedback record",type="primary")
    if submit:
        fb=pd.DataFrame([{"PROJECT_REFERENCE":project_ref,"CATEGORY":category,"FEEDBACK":message,"ANONYMOUS":anonymous,"SUBMITTED_AT_UTC":pd.Timestamp.utcnow().isoformat()}])
        st.success("Feedback record prepared. Download it to retain a copy.")
        st.download_button("Download feedback CSV",fb.to_csv(index=False).encode(),"mplads_citizen_feedback.csv","text/csv")

# ---------------- DATA QUALITY & ASSISTANT ----------------
elif page=="Data Quality & Assistant":
    section("Data quality checks")
    missing=int(df.isna().sum().sum()); dup=int(df.duplicated(subset=[idc]).sum()) if idc else int(df.duplicated().sum())
    a,b,c,d=st.columns(4); a.metric("Rows",f"{len(df):,}"); b.metric("Columns",f"{len(df.columns):,}"); c.metric("Missing cells",f"{missing:,}"); d.metric("Duplicate project IDs",f"{dup:,}")
    qc=pd.DataFrame({"Column":df.columns,"Missing values":df.isna().sum().values,"Missing %":(df.isna().mean().values*100).round(1),"Unique values":df.nunique(dropna=True).values}).sort_values("Missing %",ascending=False)
    st.dataframe(qc,use_container_width=True,hide_index=True)
    st.subheader("Column availability check")
    for label,key in [("Project ID","id"),("Project description","desc"),("District","district"),("Constituency","const"),("MP name","mp"),("Recommended amount","recommended"),("Sanction amount","sanctioned"),("Actual expenditure","spent")]:
        col= find_col(df,ALIASES[key]); st.write(("✅" if col else "⚠️")+f" {label}: {col if col else 'Not found in current exports'}")
    st.subheader("Dataset assistant (rule-based)")
    question=st.text_input("Ask about this dataset",placeholder="Example: how many completed projects? or total sanctioned amount")
    if question:
        q=question.lower()
        if "complete" in q: answer=f"There are {int((df.PROJECT_STAGE_DISPLAY=='Completed').sum()):,} records classified as completed."
        elif "sanction" in q and ("amount" in q or "fund" in q or "money" in q): answer=f"The recorded sanctioned amount is {money(df.SANCTIONED_VALUE.sum())}."
        elif "recommend" in q and ("amount" in q or "fund" in q or "money" in q): answer=f"The recorded recommended amount is {money(df.RECOMMENDED_VALUE.sum())}."
        elif "expend" in q or "actual amount" in q: answer=f"The recorded actual expenditure is {money(df.SPENT_VALUE.sum())}."
        elif "district" in q: answer="The current source exports do not include a district column, so district-wise project statistics cannot yet be calculated reliably."
        elif "risk" in q or "anomal" in q: answer=f"The screening engine marked {(df.RISK_LEVEL=='High').sum()} high-priority and {(df.RISK_LEVEL=='Medium').sum()} medium-priority records for manual review."
        elif "constituenc" in q: answer=f"There are {df.CONSTITUENCY_DISPLAY.nunique():,} distinct constituency labels in the current merged dataset."
        else: answer="I can answer questions about completed projects, sanctioned amount, recommended amount, expenditure, district-field availability, risk flags and constituency counts."
        st.info(answer)
    st.markdown('<div class="info-strip">Important data limitation: the three supplied CSV exports do not include district, latitude or longitude columns. The map can show boundaries, but district-level counts and GPS verification require verified additional fields or a project-to-district mapping file.</div>',unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(f'<div style="text-align:center;color:{PALETTE["muted"]};font-size:11px">Karnataka MPLADS Infrastructure Development & Monitoring Portal · Academic project prototype · Data and photos subject to verification</div>',unsafe_allow_html=True)


from __future__ import annotations
from pathlib import Path
import json, re, io, html, textwrap, base64, os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent
KARNATAKA_MAP_B64 = "iVBORw0KGgoAAAANSUhEUgAAAQAAAAFkCAYAAADPF+UqAAAeFklEQVR4nO3dd5glVZ3G8S8MjoSCIgcpkjKwLFFUBFxxOQjuOMCAIDIIIlFhkUF0wYSrIKgYSK6wRGFJJqKKghwEYZfZIblEQYJS5FhYwwDDzOwfp5q53X2n+3bfqjoV3s/z3Me+1XVPvercX1edOnUOiIiIiIiIiIiIiIiIiIiISFMs4juASL9SSwos1bFpy8Aww1eeOlnUdwCRfqSWlRj+h+wEH1nqSAVA6u4UYMkh2zbyEaSOVABEWkwFQJpomdRyQGrVxzUaFQBposWBs4FTUsuHfYepMlVIqaXUsiiwJ3AysNIIu74A3AdMDQwvDWkjAAgMaUExK08FQGontWwFTAWOHsPHjgwMJ3V8/qPAhtnv7gV+Exj+J9egNaACILWRWt4FXAj8A7DsGD/+BvBs9nPQ5fNHBIZT+slXR4v5DiDSi9SyPvALxn+LbyIQ5ZeoGVQApPJSyweBXwNL+87SNLoLIJWWWpYCPoe+/IVQAZCq2w74eAnHmZJalivhOJWiSwDxKrVsAqzasWlHYLeO94uXFGV7XMfgS6Ps1ygqAOJFdg/+TGBrYC3PcVpLBUB8uQJ3ei8eqQ9AxHkWmOM7RNlUAETgYWBKYIh9BymbCoAIPBYYbvMdwgcVACldaplMtSbt2Ci1TG3j48MqAOLDesAqvkN0WAXXKXmI5xylUwEQWeCI1LKy7xBlUgEQWWASMN13iDKpAIgMtm5qx/yocW2pAIgMtgewvu8QZVEBEBnsduAZ3yHKogIgpUotqwNf8J1jIV4DLggMj/kOUhYVACnbZ4E1fIdYiK8EhlN9hyiTHgaS3GXLdd3fsek84CbcY757ewk1sudxk478zHeQsrVu5JMUL7W8HTiJ6g+smYPL+avA8EffYXzQGYDkLjC8nlru8J1jFHOAgwLD+b6D+KQ+AMldalmM6s/A+0bbv/ygAiDF+Dfg332HkNGpD0Byk1qWAX4I7Ev1Ly/nA+cGhgN9B/Gp6v8niWep5W3AYcA2HZuvA84MDG8O2f0MYFpZ2aR/KgAymtOBA4Zs2wU3XHbogzNblhEoJ5e2/a8/6BJARpBaTgEOX8iv5wF34/7qz8i2XQ2sXkK0fvwRd8//4TavCjxABUC6ylbQvQhYx3eWnG0cGO7xHaIqdAkgw6SWnYFLgSV8Z8nZscB9vkNUiQqAvCW1TMAN1T2J5n35bwMuDAzzfAepEhUA6fRl4DjfIQoyJTA86ztE1agAtFhqWR53jf+PwFG4yTqlRTQSsN0+gjs1vgA3TfdEv3EK9RnfAapIdwFaLLV8ALiE6j6fn6e5wGzgGCAGbtIlgQpA66WWi2nn6L0ZuHkAOh0FPNfxPgkMb5QXqXzqA5C2en+XbVOGvJ8KXFVCFm/UByDS3XPAS75DFE0FoMVSy3uB9/rOUUF/B/ZowyxBKgDtNil7ifOfwJLAKoHhD56zlEJ9AAXL5sf7PG6GnKMDwyzPkTq9lr0W9x3EszeA/wC+Ghhm+w5TJt0FKFg2rv7K7O3vgH0CM6in2asW3wXodGhgON13CB90CVCg1LI+7i/LgI8AO6SWtf0k6uov0Mrx8fOAU4ANcKf+raQzgAKlliuBnbv86m7gv4GZgeGcclMNl1pOxM3j1yazAkPgO4RvKgAFSS37AWcz8lnWPNz01J8FXsf1E3Q+jHNKYDi6sJCZ1LId8Puij1Mx/xIYfuc7hG/qBCzOBEa/xFoUeDtu5Zxujkot3w0ML47USGpZDfgksP0Iuz0MfAt4tstcfsuNkrNJ5gIXAjN9B6kCFYDqOw83Iu0tqeV9DP6y/zu9PchzCHBqaoetftumKbz/Fhg+7TtEVegSoCCpJQQuA0yfTc0CnhyybVlgpT7bbaO/AnsHhpt9B6kKFYACpZYdQNeZFfEIsFtguMt3kCpRAShYapnvO4MA8I7A8JTvEFWjcQDF2x64xneIFpuNu7Pygu8gVaQzgBKklrNAi1B4clVgBneiygI6A5Amuw9NBTYiFQBpsi8Hhqd9h6gyFQCRFlMBkCbTWIlRaCSgNNnZqWV14OrAcKfvMFWkuwAlSC0rAg8AK/jO0lLPA7sHhht9B6kaXQKUIDA8D/zQd44WWxH4ru8QVaQCUJ7rfQcQGUoFoDyr+A7Qchukls+lttHLn42ZCkB5zvIdoOWWAU5FC6AOogJQHg0FlspRAShAalk0tcPusLR+IcoK0JOZQ6gA5Cy1bAo8BNyYWvb3nUcG+VpguMd3iCrROIAepJaVcNeQ4ObVWz37eQZwRseuJwKbw6BpvweWl1oa2KywkDKa+3ATgT7uO0iVqAB0kVqWAr7UsWkK8G5PcSQfMwLDlr5DVE0jhwJnI++GDv18GPh0YHishyZ+yvClokUap3F9AKllUdwiF9GQ14eAy3tclWfFwgKKVEijCkBqWQ74BXDUQnbZDJiZWg5KLe9YSBuboafIpCUa0QeQWtbFLYyxC713tN2Lm7F3oBNvL2AHXAffWvkmlApQH0AXTekDuAtYaoyf2TB7HZl7GpGaaNQlgIiMjQqAtMUc3wGqSAVA2mI33wGqqPYFIOvNr/1/DynU07hVgWWI2nUCppYjgFU7Nu0MLOEnjdTEMYHRykDd1KIApJaNcAN5jsHNq1eL3CJVV/lxAKlla+C/gHf6ziK1NROYEhie8x2kaip97ZxaJgO3oC+/9Od9wNW+Q1RRJU+lU8tiuBl0vu07i0iTVbIAAMsDp/sOIdJ0pRSA1LIJsEb29tXAcEMZxxWRkRVeALLT+SOBfbNNs1LLNcCJgWFm0ccXkYUr4wzgoyz48oN7aGd3YDIQdO6YWlYApg3dLpKDX/sOUEWFFYDs2fwTgX9eyC5LpJbjA8NXs/1XAy7B3e8XycsrwDdxawLIEIWMA0gtAfBL3PP1I3mABZV5W9yEmiJ52jUwXOE7RFX1VQCypZc7v7Tfw02ntSiwXD9ti/Tpb8D+gdGajCPp9xJgG+DiPIKI5Ogp3F/+O3wHqbp+RwL+GXdtpWetpQpewP173Fpf/t7k0geQWvYETkOz6Yo/TwJ7BuathVikB7k8CxAYLsXd2tMjl+LLifryj11uDwMFhhtxfQL359WmiBQr16cBA8N9wIV5tinSowNSq6dGx6rSjwOLjMHGwM2p5YjU8hnfYeoi14FAqWUH4HwGT9klUrY3cQu/DDgPuKnLfi/1uFZkY+VdAB4B1smzTZECPQhMa/Mtw7wvAfbMuT2RIq2Hu2xY0ncQX/IuAPcDZ+JOwUTqoNXThRf1MNDhwBRGfxhIxKcHgL0Cw52+g/hS2KzA2ePAqwPvBqYDm1LdKcikfQ4Erg0Mj/sO4lNp04Knlv2BT6CzAvHvD8A+gSH2HcS30sYBBIZzgZ8ASVnHFFmIP+nL75Q6ECgwXALtPuUSqRKNBBRpMRUAkRZTARBpMRUAkRYr7b58ankbcBCwVlnHFJGRlbU02GRgR+DQMo4nIr0pY2mw+3GPBy9b9LFEZGzK6AOw6MsvUkllFIDP4SZkEJGKKbwABIZ5tPyRS5Gq0m1AaZuXget8h6gKPZ4rdfJX4ImF/G4dYLUe2vhEYLg2v0j1VsZdgE2BDxZ9HGm8LwA2MNzV7ZepZStgox7amZlnqLorfD6A1PImMKHo40hjfRE4NTBaf7IIhZ0BpJalgG+gL7+MzyzgG4HhB76DNFmRlwDTcNVbZKxmAXsHhit8B2m6Qu4CZOP+JxXRtrSCvvwlKeo24GLAKgW1Lc33lO8AbVFIAQgMs4Gbi2hbRPJT1CXAsrjbNiJSYUVdAkwE/qGgtkUkJ7kXgNSyJvDTvNsVkfzlehswtUTA5cDmebYrIsXo+QwgteyZWq5OLfNTy7WpHTzuOrVsAdyBvvzSv+18B2iLnoYCp5YVcQsprtCx+U+4J6sGrItbC1CkX3OA7wDfCQyv+g7TZKMWgNTyTWAn3CKfImWaGhiu8h2iyXrpA/h64SlEhnsSeN53iKbrpQDM67JtEUpcWVha5Srgl8BDgeF/fIdpunF9iVPLh4F9gE/lG0da7p7AsLHvEG0yrnEAgeH3wCHAM/nGEZEyjXsgUNY7+/kcs4hIyfodCfh09hKRGuqrAASGG4AbcsoiIiXTtOAiLaYCIFXxHHCk7xBtowIgVXF8YLRgR9n6KgCpZRdgl1ySiEjp+j0DWCJ7ifTrU6llZd8h2qbfAvCX7CXSr82B3XyHaJt+bwPOREstSX4+n1pW8h2iTdQJKFUyCTjCd4g2yaMAHAL8MYd2RKRkfReAwJDg5gx4s/84IuyaWq0qVZbcnulPLR8HzgaWyatNaa3vAY8C1wSGxzxnabRcJ/VILY8A6+TZprTaQ8B2geFx30GaSp2AUmWTgB/5DtFkuRWA1PItYM282hPJ/Etq2dt3iKbqe2GQ1LI47tp/C2BC34lEBpsILO47RFPlcQZwLvBJUM+tFGbb1GrIeRHyKABfwy0aIlKUvYClfYdoojzGATwCHJZDFhEpme4CSF1c5DtAE6kASF3oEqAAeRWAHXNqR2RhrvYdoInyKgAH5dSOSDcxcLrvEE3UdwFILfvg7tWKFOFeYHJgeNF3kCbK4wzgMtx67iIDngOW63gdCbw+zrYeDgz35BVMBsvlYaDUkgJL5dGWNMKzgWGVzg2pZTLufv7OjO2J0S0Dw4w8w8kCfQ8FFuniqqEbAsM1wDWpZQXc4LEBk4ElcUuCr4BbdfqtdvTlL1bfZwCpZW3gPjQ7sCzQ81/t1LIWsFhgeDh7rmR9XIF4Avh6YHilwJytl0cBuBiYlkMWaQ6dttdEvwuD7A7snlMWaY5tU8vmvkPI6MZ9BpBaFgEOBM7ML440yN+APwH7AWlgxn0XQAo0rjOArLp/CX35ZeHWBHYCnmdwx55USE93AbKOmotZcPtmBWC1okKJSDlGLQCp5TTAAP9YfBwRKVMvZwB61l+kofQ4sEiLqQCItJgKgBTtBuAXvkNIdyoAUrTvBYaXfYeQ7nopAEsC/wq8VnAWaZZHgA9kDwFJRfU8EjC1HAQchxsDoKcIZTRnB0YzRVXdmIcCp5YjgFWztxvgnu8WGUoFoAbG/Jc8MJw88LMNo2WAY4HPof4EGSb2HUBGkcuMQDaMNCOQdPo7sJNJ4ht9B5GR6a+2FGG2vvz1oAIg0mIqACItllcBmAY8lVNbIlKSXAqASeKrgZ/l0ZaIlEeXACItlmcB+DHwNO4WUAy8lGPbUi/L2jA6xoZR5DuIjCy3AmCS+EFgNnCaSeI1gO2BB/NqX2plIm6A2OM2jPbwHUYWLu9LgG2BHwCYJL4d+FDO7Uv9HG7DaNXRdxMfchkJOBIbRqfihgpLex1kkvhs3yFkuDIKwM7AlUUfRyptfvbq9DrwEZPEf/SQRzKF3gWwYfQt3CPE0m6L4P6tdb6WAA7xGUqKvw24MbBJwceQepoDXOY7RNsVXQAOLrh9qZ/XgBuBqSaJNVegZ2X0AQy99pN2O8Ik8Sm+Q4ijkYBStut9B5AFyigAXy3hGCIyDmUUgHtKOIbUx17j+ZANo3+zYfRNG0Yr5x2ozcroA9ga+DnwjqKPJbXwJvAT4MJeZw2yYfRd4AvABNxj53OG7LKHSeIZXT53Nm5I+nnACSaJ3+gjdyMVXgAAbBidCZohVgaZZZI4GG0nG0bvAS4BJo2w29PAfsC1wHyTxPOzz14BTM32WQ141iTxvH5CN00pnYAmiQ8Gni3jWNI4tzHylx/cNPXXAHOBq20YrQRgkniXjn2eAubaMNqoiJB1pQU+xJdFbBi9K/t5tkniJ3NqdwrwSxtG++XUXqOpAIgvSwJ/yX5+zIbRhTm2/cGOtmUEZRaAP+E6ZESGWhv4mu8QbVTmQKC9gKtKPJ5U21xcb/7QHv2izC/xWLVRyl2AATaMdgXOAZYr87hSKX8HLgV+aJL4AQAbRj/CTR6TdwfdtcBfs58fNUn87Zzbr71SCwCADaO7yf//aKmPR00Sv3PoRhtGJwPTczrGXNy9/6NNEr+YU5uNpE5AaaIXTBJr3EkP9DCQlG1NG0Y/sWG0/JDtD+Amlc3DRBtGG+bUVqP5KADf93BMqY4JwL7AhTaM3jaw0STxGbgRfXkIgcNyaqvRfBSAXwP/7eG4Ui2TgVtsGK3bse23ObX9XyaJNd1YD0ovACaJn0fLiInzcvYa8EVgK+A3uEuCB8bZ7o/7StUi6gQUn57P/iAAYJL4VeBW3HBeAGwYnQ98aozt7gsMezpQhvPVCfgY8IKnY0t1vMOG0Wqj7HMw8GXcwz6drytxDwF1vi7PPjNND/30pvRxAANsGH2E/K75pL5uxa0P8Eq/DdkwCoEzgD1xcw4caJJ4br/tNpnP24B/AK7zeHyphi3JaXpwk8QJcD7wDPBp4Ed5tNtk3gqASeLXgWm44ZrSbu+zYTS987bgeJkk/i1wU/b2s/22N1Y2jFa0YbRe2ccdL68DgUwSvwCcBmiqpnZbBjgZyGs58cLHANgwOtiGUbf5DQ8GarPcmbc+gE7ZQ0JaJUZuMUn8T/02YsNoWeBC4L3AdSaJ9+m3zSHtH4y7vJgHDO27WBK40STxlGEfrKCq3Aa8BXfv96O+g4g3rzPC/XsbRpOA9wC/yjbNXlgHn0nil4EdbRh9IO+QmRtwYxQ2BlYa8rvLqNH8l5U4AwCwYbQbcC7udFDaZ8QVg2wYHQsc07HpNOBB4HcmiR8qOlyXPL8HtuvyqxNMEg9bC8OG0f64s4NLskvfSqhMAQCwYXQD8M++c0jpZgI7miTuOnFsNr/f0cD6XX79CPAScDFdOpRNEue6LoUNo4m4PoZvAEt32eUs4FTc/Aad8xJuijvjvhc4zyTxD/LMNV5VKwAbAXf7ziGl29sk8UUj7WDD6P24MQNjdYBJ4nPHF2tYhsnAx4AD+2zqDmBPH2cuQ1WlD0Da7YoC2z7dhtEGwNeyW89jZsNoU2Bb4ARgiRwybQ6sCXgvAFWbD2AerjNIJC8TcQ8ZjTbk+C02jJbs+HkbXIE6iXy+/JVSqQJgkvg+4FjfOaR0O5VwjEtH28GG0Qo2jA4HZtgwOjz7+UbcrMV5ugt4POc2x0WXAFIFZ9owOir7+VfAL4FtGNyJtlQJObYGBu5ELPSORA5uNEn8YIHt96yKBeD3uNFUa/kOIqVZGnh39vO7GXy7r3DZ4qMTGVxwirSNDaNJVegErNRdgAE2jG4F3u87hzTKg8BOA395bRhNAL6Fe14gpPzvwodNEl9f8jGHqeIZAMATwK7Zz5ePtKNIj9YDrrBh9Ofs/WLAjh5yPIMrOv/n4djDVPIMoJMNo/m+M4jkqOu6CL5UugDYMHon8LDvHCI5egO4v+P9GcCZJonn+QhT1UsAbBhtBYw4OkykhibihgUPOB1YHPc4dOkqNQ5giA2BdXyHECnB92wYnW7DqIxbnYNU9gxApEUWw3UMTrJh9CpwHO4hJ4DNcGsmTsfNPTA3e9w5twNX1d246/93+Q4iUpKBx4u7jYwc2PYokFsnYmUvAUwSz8A9OikiBalsARCR4qkAiLRY1QvAcb4DiDRZpQuASeLbfGcQabJKFwARKZYKgEiLqQCI1MvH82xMBUCkXnKdM1MFQKTF6lAADvUdQKRCzrFhtHZejdWhAPwGuNl3CJGK2AI4Iq/GKj0hyAAbRmfR/2osIk0xF3iz4/1ncX0DV5skTsfSUJWfBuyU4BYNqcMZi0jRJmSvAedl/3mJDaMvdu5okvjJkRqqxRkAgA2jZ4CVfecQqROTxCN+x/UXVaTFVABEWqxOBeBjvgOINE1dOgFhcK+niIxsFvDSaDvV6QzgCeAW3yFEamAWsLdJ4jVG27E2BcAkcYxbqllERjbTJPEVvexYmwIgIj37Uq871q0AfA24x3cIkaaoVQEwSayFQkVGdhGD1x4cUZ3uAojIyE4FrjJJ/EqvH1ABEGmGY4HjTBKP6XZ5rS4BRKSr+4GfjvXLD/UsADv7DiBSMU+aJL5vPB+sYwF4E3jBdwiRingO+Mp4P1y7AmCS+HG0YpDIgOkmif93vB+uXQEQkfzUtQDMz14ibTMvew38++9rUp9aFgCTxKcC1ncOkZLdDqxpkngCcBTwB+AiG0ZTx9tgLQuASIU8Azw85PVaQce6zCTxEwAmib8P7AFcDBxjw2j78TRY54FAP8FVQIBjgInekkgbvYHrjL7cJPG9nb+wYXQYcFqOx7oC99d/0NOwJomfAz7ZT8O1mRR0JDaMUmAp3zmkVT5hkvhn3X5hw2hRYE/gZGClbPN5wNez9ycCmwPLj9D+JbjTfICXTBLPyiHzMHU+AwDAhtG/Am/3nUNaZR7u/ntXJonnARfbMHoCuA735Z9ukvg1IAa2t2H0Udxf9gl0vxSflc2BUajaFwDgAzTjv4fUx2kmiW8YbSeTxDeykEtTk8S/ASbaMDoI+DGe/g034YvzNPDQkG1rAIt7yCLNdxtwSl6NmSQ+y4bR3cDewA4dv3omr2OMpBF9AENllwU/8p1DGmljk8SNmZSmqbcBLwLuHXUvkZZrZAEwSfwyMBXYC5jjN400xDzcApyNGoHayEuATjaMNgEO7di0NK4wiIzFN00Sf8N3iLw1vgAMZcPo7cB3yHGNdWmUF4DpuBF907NtpwC3myRu3NlkE+4CjIlJ4tdtGD3mO4dU0tO4AT43Ze9v9RmmDK0rAJmzgDWBDYDNgNW8ppGqmGKS+A7fIcrUukuAoWwYbQlcw/DRhBPQ8wVtMgdYzyTxY76DlKn1BWBhbBgdiDtTkHY4wiRxbgN86qKRtwH7ZcNoMXRZIC2gAtDd8rh51kUaTQWguzeA//MdQqRoKgBdZCMJf4ibglyksVQAFsIk8fnAYb5zSGk+aMNoGd8hyqa7AKOwYfQeYD/gQ8AqLJjhRZrnbuAMk8Q/9h2kLG0dCNQzk8S34+Zjw4bR8fSxCotU3sbA6r5DlEmXAD2yYbQcMMl3DpE8qQD0bj3g475DSKH+hptmuzVUAEQWuGjoFN9NpwLQu3uA4ylu0Qfx60ngP3yHKJvuAoxRNoHjRr5zSK4ewj0GfKfvIGXTGcDYaTah5vl5G7/8oNuA4/EKMBtYwncQ6ct8IAHOwK3Y00q6BBgHG0bbALsC6wOTPceRsbsTuM4k8dG+g/imAtAHG0bLAt8GDkaXU3XxBLCFSeInfQepAhWAHGhx0lp51CTxO32HqAr91crHdsBffIcQGSudAeTEhtFGwOXAur6zyIheBb6Ee+incdN8j5UKQI5sGK0K/Bz4J99ZZFRn0PtZ27Umie8uMowvKgA5s2G0Eu4f18d8Z5HcPIFbFfgQk8RP+Q6TJxWAAtgwWgI4AHd3YGPPcSQ/twK7NekOggpAgWwYLQ68F7gAWMdzHMmHlgeX3pgkfs0k8c3ALri15p4DXvQaSvo1ffRd6kNnACWzYbQ8rqPQ+M4i46IzABk/k8Qv4iYW2bDjNdtrKOlFChyNe3KwMXQGUAE2jL4PfMF3DhnRp7OZohtFZwDVcI3vADKimcAVvkMUQQWgGu4CrvQdQrr6LfAxk8SJ7yBF0CVARdgw2gl3u3BZz1Gkg0niRn9HdAZQESaJrwam4gabpD1+7Pls/1uBpwuK1kZzcP+bTvMdpGiNrm51ZcNoV2Dl7O0mwKFddjsZ+JVJ4uuzz5xMw+5Rl+Qc3DV+p9kmiS/wEaZsmhKsgkwSXz7wsw2jRYEjs7e7Ae8HjgLmmCSe5yFeE/wZ99f9Plr+v6MKQMVl/zhfz95eTMsWrijA08AuJokf8B2kCtQHIG1zgb78C+gMoDmOB9Zm+OrFW5cfpbL+Cvyn7xBVok7AhrNhNN93hgr5qkniE3yHqBJdAjTfFtRjvsLbgItwg6KK8DxueTfpoDOAFrBhtAEL1r3/Nm6OAt9iYL+O9382Sfy4DaO1gc2Bs4HlOn7/JDC0t34GbvalARFwHO4W6sSO4wDcaZJ453yiN4cKQMvYMFoOuBTYwWOM/wWmmSR+ZGE72DB6D+6Ox3rZplVMEj/bS+M2jD6DKwaYJD6mz6yNpgLQQjaMdgfOws+w49eAo00Snzrajtkkqz8DzsP13s8tOlzbqAC0lA2jycBqQzZ/F1ix4EMfaZL4pIKPIT1SAZC32DA6B9i/Y9MNwOPAVsCkHA5xJ7CzSeJ41D2lFLoLIJ1Owq2Yew9utaM9TBLvC+wMHJT9brxeB87Rl79adAYgb7FhtDJuzrvrF/L744GvjLP5GSaJtxx3OCmERgLKW7Je9q5ffmkmXQKIiIiIiIiIiIiIiIiIiIiIiDTA/wOk4JCZKPtAAgAAAABJRU5ErkJggg=="

st.set_page_config(page_title="Karnataka MPLADS | Development Intelligence", page_icon="🏛️", layout="wide", initial_sidebar_state="expanded")

PALETTE = {"forest":"#092F26", "emerald":"#164E3D", "gold":"#D2AE62", "ivory":"#F5F1E7", "paper":"#FFFEFA", "red":"#A83232", "ink":"#1E3029", "muted":"#68766E", "line":"#E7E1D4"}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
:root {{ color-scheme: light; }}
.stApp {{ background:{PALETTE['ivory']}; color:{PALETTE['ink']}; }}
.block-container {{ max-width:1540px; padding-top:1.1rem; padding-bottom:3rem; }}
[data-testid="stSidebar"] {{ background:linear-gradient(180deg,{PALETTE['forest']},{PALETTE['emerald']}); }}
[data-testid="stSidebar"] * {{ color:#F8F5EC !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] * {{ color:#17382C !important; }}
[data-testid="stSidebar"] .stRadio label {{ padding:4px 0; }}
.gov-top {{ background:linear-gradient(110deg,{PALETTE['forest']},#174D3A); border:1px solid #C6A75F; border-bottom:4px solid {PALETTE['gold']}; border-radius:18px; padding:18px 22px; color:white; box-shadow:0 9px 24px #092f2618; }}
.gov-top h1 {{ color:#fff; font-family:'Playfair Display',serif; font-size:clamp(23px,3vw,34px); margin:0; }}
.gov-top p {{ color:#E8E5D8; margin:4px 0 0; font-size:13px; }}
.kicker {{ color:#E4C77F; text-transform:uppercase; letter-spacing:2px; font-weight:800; font-size:10px; margin-bottom:5px; }}
.hero {{ min-height:190px; border-radius:0 0 18px 18px; padding:26px 30px; margin:0 0 20px; display:flex; flex-direction:column; justify-content:center; color:white; background:linear-gradient(110deg,#092F26,#164E3D); border:1px solid #D2AE62; border-top:0; box-shadow:0 10px 25px #092f2620; }}
.vidhana-photo img {{ border-radius:18px 18px 0 0; border:1px solid #D2AE62; display:block; }}
.hero h2 {{ color:#fff; font-family:'Playfair Display',serif; font-size:clamp(27px,4vw,42px); max-width:760px; margin:0 0 8px; }}
.hero p {{ color:#F4F1E8; max-width:720px; font-size:15px; }}
.hero-pill {{ display:inline-block; width:max-content; background:{PALETTE['gold']}; color:{PALETTE['forest']}; padding:6px 12px; border-radius:99px; font-weight:800; font-size:10px; letter-spacing:1.2px; margin-bottom:12px; }}
.section-title {{ color:{PALETTE['forest']}; font-family:'Playfair Display',serif; font-size:23px; font-weight:700; border-left:5px solid {PALETTE['gold']}; padding-left:12px; margin:25px 0 13px; }}
div[data-testid="stMetric"] {{ background:{PALETTE['paper']}; border:1px solid {PALETTE['line']}; border-radius:14px; padding:14px 16px; box-shadow:0 4px 14px #092f2608; }}
div[data-testid="stMetricLabel"] {{ color:{PALETTE['muted']}; font-weight:700; }}
div[data-testid="stMetricValue"] {{ color:{PALETTE['forest']}; font-weight:800; }}
[data-testid="stDataFrame"] {{ border:1px solid {PALETTE['line']}; border-radius:12px; }}
.stButton button, .stDownloadButton button {{ border-radius:10px; border:1px solid {PALETTE['gold']}; font-weight:700; }}
.stButton button[kind="primary"] {{ background:{PALETTE['forest']}; color:#fff; }}
.info-strip {{ background:#FFF9E9; border-left:4px solid {PALETTE['gold']}; padding:12px 15px; border-radius:8px; color:#66552F; font-size:12px; }}
.photo-caption {{ background:{PALETTE['paper']}; border:1px solid {PALETTE['line']}; padding:12px; border-radius:0 0 12px 12px; margin-top:-8px; }}
.small-muted {{ color:{PALETTE['muted']}; font-size:12px; }}
footer {{ visibility:hidden; }}
</style>
""", unsafe_allow_html=True)

def norm_col(c): return re.sub(r"[^A-Z0-9]+", "_", str(c).strip().upper()).strip("_")
def clean_frame(d):
    d=d.copy(); d.columns=[norm_col(c) for c in d.columns]; return d
def find_col(d, names): return next((n for n in names if n in d.columns), None)
def numeric(s): return pd.to_numeric(s.astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce").fillna(0)
def textcol(d, col, default="Unknown"):
    if col and col in d: return d[col].fillna(default).astype(str).str.strip().replace("", default)
    return pd.Series(default, index=d.index, dtype="object")
def money(v):
    v=float(v or 0)
    if abs(v)>=1e7: return f"₹{v/1e7:,.2f} Cr"
    if abs(v)>=1e5: return f"₹{v/1e5:,.2f} L"
    return f"₹{v:,.0f}"
def section(t): st.markdown(f'<div class="section-title">{html.escape(t)}</div>', unsafe_allow_html=True)
def safe_unique(s): return sorted([str(x) for x in s.dropna().unique() if str(x).strip() and str(x).lower() not in ["nan","unknown"]])

ALIASES={
 "id":["WORK_RECOMMENDATION_DTL_ID","WORK_RECOMMENDATION_ID","PROJECT_ID","WORK_ID","ID"],
 "desc":["WORK_DESCRIPTION","WORK_NAME","PROJECT_DESCRIPTION","DESCRIPTION","NAME_OF_WORK"],
 "const":["CONSTITUENCY","PARLIAMENTARY_CONSTITUENCY","PC_NAME","LS_CONSTITUENCY"],
 "mp":["MP_NAME","MEMBER_NAME","HONOURABLE_MP","NAME_OF_MP"],
 "district":["DISTRICT","DISTRICT_NAME","DISTRICTNAME","WORK_DISTRICT","DISTRICT_NM"],
 "recommended":["RECOMMENDED_AMOUNT","RECOMMENDATION_AMOUNT","RECOMMENDED_COST","ESTIMATED_COST"],
 "sanctioned":["SANCTION_AMOUNT","SANCTIONED_AMOUNT","APPROVED_AMOUNT","SANCTIONED_COST"],
 "spent":["ACTUAL_AMOUNT","EXPENDITURE","AMOUNT_SPENT","EXPENDITURE_AMOUNT","UTILIZED_AMOUNT"],
 "date":["RECOMMENDATION_DATE","SANCTION_DATE","WORK_DATE","DATE"],
 "status":["WORK_STAGE","STATUS","WORK_STATUS","PROJECT_STATUS","STAGE"],
}

def read_upload_or_local(upload, filename):
    if upload is not None:
        try: return clean_frame(pd.read_csv(upload, low_memory=False))
        except Exception as e: st.error(f"Could not read {filename}: {e}"); return pd.DataFrame()
    p=BASE/filename
    if p.exists():
        try: return clean_frame(pd.read_csv(p, low_memory=False))
        except Exception as e: st.warning(f"Could not read {filename}: {e}")
    return pd.DataFrame() 

# ============================================================
# PART 2 — DATA LOADING, STANDARDISATION AND GLOBAL FILTERS
# ============================================================

st.sidebar.markdown("## Karnataka MPLADS")
st.sidebar.caption("Project intelligence and monitoring")

with st.sidebar.expander("Upload / replace source datasets", expanded=False):
    up_recommended = st.file_uploader("Recommended projects CSV", type=["csv"], key="up_rec")
    up_sanctioned = st.file_uploader("Sanctioned projects CSV", type=["csv"], key="up_san")
    up_completed = st.file_uploader("Completed projects CSV", type=["csv"], key="up_comp")

rec_df = read_upload_or_local(up_recommended, "mplads_recommended.csv")
san_df = read_upload_or_local(up_sanctioned, "mplads_sanctioned.csv")
com_df = read_upload_or_local(up_completed, "mplads_completed.csv")

frames = []
for frame, source in [
    (rec_df, "Recommended"),
    (san_df, "Sanctioned"),
    (com_df, "Completed")
]:
    if not frame.empty:
        temp = frame.copy()
        temp["_SOURCE_STAGE"] = source
        frames.append(temp)

if frames:
    raw = pd.concat(frames, ignore_index=True, sort=False)

    id_col = find_col(raw, ALIASES["id"])
    if id_col:
        raw["_ID_SORT"] = raw[id_col].astype(str)
        priority = {"Recommended": 1, "Sanctioned": 2, "Completed": 3}
        raw["_PRIORITY"] = raw["_SOURCE_STAGE"].map(priority).fillna(0)
        raw = raw.sort_values("_PRIORITY")
        raw = raw.groupby("_ID_SORT", as_index=False).first()
        raw = raw.drop(columns=["_ID_SORT", "_PRIORITY"], errors="ignore")
    else:
        raw = raw.drop_duplicates()
else:
    raw = pd.DataFrame()

df = raw.copy()

if not df.empty:
    def assign_canonical(key, target):
        source_col = find_col(df, ALIASES[key])
        if source_col:
            df[target] = df[source_col]
        elif target not in df.columns:
            df[target] = None

    assign_canonical("id", "PROJECT_ID")
    assign_canonical("desc", "PROJECT_DESCRIPTION")
    assign_canonical("const", "CONSTITUENCY")
    assign_canonical("mp", "MP_NAME")
    assign_canonical("district", "DISTRICT")
    assign_canonical("recommended", "RECOMMENDED_AMOUNT")
    assign_canonical("sanctioned", "SANCTION_AMOUNT")
    assign_canonical("spent", "EXPENDITURE")
    assign_canonical("date", "PROJECT_DATE")
    assign_canonical("status", "STATUS")

    for col in ["PROJECT_ID", "PROJECT_DESCRIPTION", "CONSTITUENCY",
                "MP_NAME", "DISTRICT", "STATUS"]:
        df[col] = textcol(df, col)

    df["RECOMMENDED_AMOUNT"] = numeric(df["RECOMMENDED_AMOUNT"])
    df["SANCTION_AMOUNT"] = numeric(df["SANCTION_AMOUNT"])
    df["EXPENDITURE"] = numeric(df["EXPENDITURE"])

    if "WORK_CATEGORY" in df.columns:
        df["CATEGORY"] = textcol(df, "WORK_CATEGORY")
    elif "CATEGORY" not in df.columns:
        df["CATEGORY"] = "Not specified"

    df["STATUS"] = df["STATUS"].astype(str).str.strip()
    df.loc[df["STATUS"].isin(["", "nan", "None", "Unknown"]), "STATUS"] = \
        df.loc[df["STATUS"].isin(["", "nan", "None", "Unknown"]), "_SOURCE_STAGE"]

    df["STATUS"] = df["STATUS"].replace({
        "Completed": "Completed",
        "comple ted": "Completed",
        "Sanctioned": "Sanctioned",
        "Recommended": "Recommended"
    })

    df["PROJECT_DATE"] = pd.to_datetime(df["PROJECT_DATE"], errors="coerce", dayfirst=True)
    df["LATITUDE"] = pd.to_numeric(df.get("LATITUDE", pd.Series(index=df.index)), errors="coerce")
    df["LONGITUDE"] = pd.to_numeric(df.get("LONGITUDE", pd.Series(index=df.index)), errors="coerce")

    df["BALANCE_AMOUNT"] = (df["SANCTION_AMOUNT"] - df["EXPENDITURE"]).clip(lower=0)
    df["UTILISATION_PERCENT"] = (
        df["EXPENDITURE"] / df["SANCTION_AMOUNT"].replace(0, pd.NA) * 100
    ).fillna(0).clip(lower=0, upper=100)

    df["STATUS_GROUP"] = df["STATUS"].astype(str).str.lower().apply(
        lambda x: "Completed" if "complet" in x else
        "Sanctioned" if "sanction" in x or "approved" in x else
        "Recommended" if "recommend" in x else
        "Other / Unknown"
    )
else:
    df = pd.DataFrame(columns=[
        "PROJECT_ID", "PROJECT_DESCRIPTION", "CONSTITUENCY", "MP_NAME",
        "DISTRICT", "STATUS", "CATEGORY", "RECOMMENDED_AMOUNT",
        "SANCTION_AMOUNT", "EXPENDITURE", "BALANCE_AMOUNT",
        "UTILISATION_PERCENT", "PROJECT_DATE", "LATITUDE", "LONGITUDE",
        "STATUS_GROUP"
    ])

# Global navigation
page_options = [
    "Executive Overview",
    "Karnataka District Map",
    "Project Lifecycle",
    "Financial Intelligence",
    "MP & Constituency Analysis",
    "AI Investigation & Delays",
    "Project Explorer",
    "Infrastructure Gallery",
    "Project Evidence & Progress",
    "Reports Centre",
    "Citizen Feedback",
    "Data Quality & AI Assistant"
]

page = st.sidebar.radio("MAIN NAVIGATION", page_options, index=0)
st.sidebar.markdown("---")
st.sidebar.caption("Karnataka Public Works Department")
st.sidebar.caption("MPLADS monitoring prototype")

# Global filters
st.sidebar.markdown("### Dashboard filters")
if df.empty:
    filtered = df.copy()
    st.sidebar.warning("Upload the three MPLADS CSV files to activate project analytics.")
else:
    districts = safe_unique(df["DISTRICT"])
    constituencies = safe_unique(df["CONSTITUENCY"])
    mps = safe_unique(df["MP_NAME"])
    statuses = safe_unique(df["STATUS_GROUP"])
    categories = safe_unique(df["CATEGORY"])

    selected_districts = st.sidebar.multiselect("District", districts)
    selected_const = st.sidebar.multiselect("Constituency", constituencies)
    selected_mps = st.sidebar.multiselect("MP", mps)
    selected_status = st.sidebar.multiselect("Project status", statuses)
    selected_categories = st.sidebar.multiselect("Work category", categories)

    filtered = df.copy()
    if selected_districts:
        filtered = filtered[filtered["DISTRICT"].isin(selected_districts)]
    if selected_const:
        filtered = filtered[filtered["CONSTITUENCY"].isin(selected_const)]
    if selected_mps:
        filtered = filtered[filtered["MP_NAME"].isin(selected_mps)]
    if selected_status:
        filtered = filtered[filtered["STATUS_GROUP"].isin(selected_status)]
    if selected_categories:
        filtered = filtered[filtered["CATEGORY"].isin(selected_categories)]

st.sidebar.markdown("---")
st.sidebar.metric("Projects in current view", f"{len(filtered):,}")

# Common values used by all dashboard pages
total_projects = len(filtered)
total_recommended = filtered["RECOMMENDED_AMOUNT"].sum() if total_projects else 0
total_sanctioned = filtered["SANCTION_AMOUNT"].sum() if total_projects else 0
total_expenditure = filtered["EXPENDITURE"].sum() if total_projects else 0
total_balance = filtered["BALANCE_AMOUNT"].sum() if total_projects else 0
completed_count = int((filtered["STATUS_GROUP"] == "Completed").sum()) if total_projects else 0
sanctioned_count = int((filtered["STATUS_GROUP"] == "Sanctioned").sum()) if total_projects else 0
recommended_count = int((filtered["STATUS_GROUP"] == "Recommended").sum()) if total_projects else 0

def show_empty():
    st.warning(
        "No project records are available. Upload your recommended, sanctioned "
        "and completed MPLADS CSV files in the sidebar."
    )

def show_table(data, columns=None, height=420):
    if data.empty:
        st.info("No records match the current filters.")
    else:
        view = data[columns] if columns else data
        st.dataframe(view, use_container_width=True, hide_index=True, height=height)

def download_csv(data, filename, label="Download CSV"):
    payload = data.to_csv(index=False).encode("utf-8-sig")
    st.download_button(label, payload, file_name=filename, mime="text/csv")

# Header shared by all pages
st.markdown("""
<div class="gov-top">
  <div class="kicker">Government of Karnataka · Public Works · MPLADS</div>
  <h1>Public Works Department</h1>
  <p>MPLADS Project Monitoring & Infrastructure Intelligence</p>
</div>
""", unsafe_allow_html=True)

if page != "Executive Overview":
    st.markdown(
        f'<div class="section-title">{html.escape(page)}</div>',
        unsafe_allow_html=True
    )


# ============================================================
# PART 3 — EXECUTIVE OVERVIEW AND DISTRICT INTELLIGENCE
# ============================================================

if page == "Executive Overview":
    st.markdown("""
    <div class="hero">
      <div class="hero-pill">KARNATAKA · PUBLIC WORKS · INFRASTRUCTURE MONITORING</div>
      <h2>Karnataka MPLADS Infrastructure Development & Monitoring Portal</h2>
      <p>Project lifecycle · District intelligence · Financial monitoring · Explainable risk screening</p>
    </div>
    """, unsafe_allow_html=True)

    # Vidhana Soudha photograph
    vidhana_url = (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/"
        "0/01/Vidhana_Soudha%2C_Bengaluru.jpg/960px-Vidhana_Soudha%2C_Bengaluru.jpg"
    )
    try:
        st.image(
            vidhana_url,
            use_container_width=True,
            caption="Vidhana Soudha, Bengaluru — seat of the Karnataka Legislature"
        )
    except Exception:
        st.info("Vidhana Soudha photograph could not be loaded. Check internet access.")

    st.caption("Illustrative public-facing dashboard prototype. Verify all official figures before publication.")

    if filtered.empty:
        show_empty()
    else:
        section("Executive performance indicators")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total projects", f"{total_projects:,}")
        k2.metric("Recommended value", money(total_recommended))
        k3.metric("Sanctioned value", money(total_sanctioned))
        k4.metric("Expenditure recorded", money(total_expenditure))

        k5, k6, k7, k8 = st.columns(4)
        k5.metric("Completed projects", f"{completed_count:,}")
        k6.metric("Sanctioned projects", f"{sanctioned_count:,}")
        k7.metric("Recommended projects", f"{recommended_count:,}")
        utilisation = (
            total_expenditure / total_sanctioned * 100
            if total_sanctioned else 0
        )
        k8.metric("Recorded utilisation", f"{utilisation:.1f}%")

        section("Project status distribution")
        a, b = st.columns([1, 1])
        with a:
            status_counts = filtered["STATUS_GROUP"].value_counts().reset_index()
            status_counts.columns = ["Status", "Projects"]
            fig = px.pie(
                status_counts, names="Status", values="Projects",
                hole=0.58, title="Project portfolio by status"
            )
            fig.update_layout(margin=dict(t=45, b=5, l=5, r=5))
            st.plotly_chart(fig, use_container_width=True)
        with b:
            stage_amounts = filtered.groupby("STATUS_GROUP", as_index=False)[
                "SANCTION_AMOUNT"
            ].sum()
            fig = px.bar(
                stage_amounts, x="STATUS_GROUP", y="SANCTION_AMOUNT",
                title="Sanctioned amount by project status",
                labels={"STATUS_GROUP": "Status", "SANCTION_AMOUNT": "Amount (₹)"}
            )
            st.plotly_chart(fig, use_container_width=True)

        section("Financial snapshot")
        fin = pd.DataFrame({
            "Financial measure": ["Recommended", "Sanctioned", "Expenditure", "Balance"],
            "Amount (₹)": [
                total_recommended, total_sanctioned,
                total_expenditure, total_balance
            ]
        })
        fig = px.bar(
            fin, x="Financial measure", y="Amount (₹)",
            title="Financial overview"
        )
        st.plotly_chart(fig, use_container_width=True)

        section("Top constituencies by project count")
        top_const = (
            filtered.groupby("CONSTITUENCY", as_index=False)
            .size().rename(columns={"size": "Projects"})
            .sort_values("Projects", ascending=False).head(10)
        )
        if not top_const.empty:
            fig = px.bar(
                top_const.sort_values("Projects"),
                x="Projects", y="CONSTITUENCY", orientation="h",
                title="Top 10 constituencies"
            )
            st.plotly_chart(fig, use_container_width=True)

        section("Recent project records")
        show_table(
            filtered.sort_values("PROJECT_DATE", ascending=False, na_position="last"),
            ["PROJECT_ID", "PROJECT_DESCRIPTION", "MP_NAME", "CONSTITUENCY",
             "DISTRICT", "STATUS", "SANCTION_AMOUNT"],
            height=350
        )

        section("Infrastructure photographs")
        photo_items = [
            ("Road construction", "https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=900"),
            ("Bridge construction", "https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=900"),
            ("Public buildings", "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=900"),
            ("Rural infrastructure", "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=900"),
            ("Urban development", "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=900"),
            ("Road paving", "https://images.unsplash.com/photo-1545459720-aac8509eb02e?w=900"),
            ("Bridge deck works", "https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=900"),
            ("Public facility works", "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=900"),
            ("Site development", "https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=900")
        ]
        for start in range(0, len(photo_items), 3):
            cols = st.columns(3)
            for col, item in zip(cols, photo_items[start:start+3]):
                with col:
                    st.image(item[1], use_container_width=True)
                    st.caption(item[0])
        st.caption("Illustrative reference photographs only; these are not verified images of individual MPLADS works.")

elif page == "Karnataka District Map":
    section("Karnataka district intelligence")
    st.markdown(
        '<div class="info-strip">District-level figures are shown only when district names '
        'are present in the uploaded source records. No district assignment is invented.</div>',
        unsafe_allow_html=True
    )

    if filtered.empty:
        show_empty()
    else:
        district_data = (
            filtered.groupby("DISTRICT", as_index=False)
            .agg(
                Projects=("PROJECT_ID", "count"),
                Sanctioned=("SANCTION_AMOUNT", "sum"),
                Expenditure=("EXPENDITURE", "sum")
            )
            .sort_values("Projects", ascending=False)
        )
        known = district_data[
            ~district_data["DISTRICT"].str.lower().isin(["unknown", "not specified", "nan"])
        ]

        if known.empty:
            st.warning(
                "Your current CSV files do not contain verified district names. "
                "Upload a district-mapped dataset to enable accurate district-level results."
            )
        else:
            st.metric("District names found in source data", f"{known['DISTRICT'].nunique():,}")
            left, right = st.columns([1.25, 1])
            with left:
                fig = px.bar(
                    known.head(20).sort_values("Projects"),
                    x="Projects", y="DISTRICT", orientation="h",
                    title="Project count by district"
                )
                st.plotly_chart(fig, use_container_width=True)
            with right:
                fig = px.treemap(
                    known, path=["DISTRICT"], values="Projects",
                    color="Sanctioned", title="District project portfolio"
                )
                st.plotly_chart(fig, use_container_width=True)

            st.markdown("#### District performance table")
            show_table(district_data, height=450)

        lat_ok = filtered["LATITUDE"].between(11.5, 18.5)
        lon_ok = filtered["LONGITUDE"].between(74.0, 78.8)
        geo = filtered[lat_ok & lon_ok].dropna(subset=["LATITUDE", "LONGITUDE"])
        if not geo.empty:
            st.markdown("#### Verified coordinate-based project locations")
            fig = px.scatter_mapbox(
                geo, lat="LATITUDE", lon="LONGITUDE",
                hover_name="PROJECT_DESCRIPTION",
                hover_data=["DISTRICT", "CONSTITUENCY", "STATUS"],
                color="STATUS_GROUP", zoom=5,
                mapbox_style="open-street-map", height=550
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(
                "No valid project latitude/longitude coordinates were found. "
                "The map cannot display project pins until verified coordinates are supplied."
            )

elif page == "Project Lifecycle":
    section("Project lifecycle monitoring")
    if filtered.empty:
        show_empty()
    else:
        lifecycle = (
            filtered.groupby("STATUS_GROUP", as_index=False)
            .agg(Projects=("PROJECT_ID", "count"),
                 Recommended=("RECOMMENDED_AMOUNT", "sum"),
                 Sanctioned=("SANCTION_AMOUNT", "sum"),
                 Expenditure=("EXPENDITURE", "sum"))
        )
        c1, c2, c3 = st.columns(3)
        c1.metric("Recommended", f"{recommended_count:,}")
        c2.metric("Sanctioned", f"{sanctioned_count:,}")
        c3.metric("Completed", f"{completed_count:,}")

        fig = px.funnel(
            lifecycle, x="Projects", y="STATUS_GROUP",
            title="Project lifecycle funnel"
        )
        st.plotly_chart(fig, use_container_width=True)
        show_table(lifecycle)

        st.markdown("#### Projects requiring stage confirmation")
        uncertain = filtered[filtered["STATUS_GROUP"] == "Other / Unknown"]
        show_table(uncertain, height=300)  



# ============================================================
# PART 4 — FINANCE, MP ANALYSIS, RISK, EXPLORER AND GALLERY
# ============================================================

elif page == "Financial Intelligence":
    section("Financial intelligence")
    if filtered.empty:
        show_empty()
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Recommended amount", money(total_recommended))
        c2.metric("Sanctioned amount", money(total_sanctioned))
        c3.metric("Expenditure recorded", money(total_expenditure))

        c4, c5, c6 = st.columns(3)
        c4.metric("Balance amount", money(total_balance))
        c5.metric("Utilisation", f"{utilisation:.1f}%")
        c6.metric("Projects with sanction", f"{int((filtered['SANCTION_AMOUNT'] > 0).sum()):,}")

        st.markdown("#### Financial amounts by constituency")
        finance_const = (
            filtered.groupby("CONSTITUENCY", as_index=False)
            .agg(
                Recommended=("RECOMMENDED_AMOUNT", "sum"),
                Sanctioned=("SANCTION_AMOUNT", "sum"),
                Expenditure=("EXPENDITURE", "sum")
            )
        )
        if not finance_const.empty:
            melted = finance_const.melt(
                id_vars="CONSTITUENCY",
                value_vars=["Recommended", "Sanctioned", "Expenditure"],
                var_name="Measure", value_name="Amount"
            )
            fig = px.bar(
                melted, x="CONSTITUENCY", y="Amount", color="Measure",
                barmode="group", title="Financial comparison by constituency"
            )
            fig.update_layout(xaxis_tickangle=-35)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Project-wise financial register")
        show_table(
            filtered.sort_values("SANCTION_AMOUNT", ascending=False),
            ["PROJECT_ID", "PROJECT_DESCRIPTION", "CONSTITUENCY",
             "RECOMMENDED_AMOUNT", "SANCTION_AMOUNT", "EXPENDITURE",
             "BALANCE_AMOUNT", "UTILISATION_PERCENT"]
        )

elif page == "MP & Constituency Analysis":
    section("MP and constituency performance")
    if filtered.empty:
        show_empty()
    else:
        mp_data = (
            filtered.groupby(["MP_NAME", "CONSTITUENCY"], as_index=False)
            .agg(
                Projects=("PROJECT_ID", "count"),
                Recommended=("RECOMMENDED_AMOUNT", "sum"),
                Sanctioned=("SANCTION_AMOUNT", "sum"),
                Expenditure=("EXPENDITURE", "sum"),
                Completed=("STATUS_GROUP", lambda x: (x == "Completed").sum())
            )
        )
        left, right = st.columns(2)
        with left:
            fig = px.bar(
                mp_data.sort_values("Projects", ascending=False).head(15),
                x="MP_NAME", y="Projects", color="CONSTITUENCY",
                title="Projects by MP"
            )
            fig.update_layout(xaxis_tickangle=-35)
            st.plotly_chart(fig, use_container_width=True)
        with right:
            fig = px.bar(
                mp_data.sort_values("Sanctioned", ascending=False).head(15),
                x="CONSTITUENCY", y="Sanctioned",
                title="Sanctioned amount by constituency"
            )
            fig.update_layout(xaxis_tickangle=-35)
            st.plotly_chart(fig, use_container_width=True)
        show_table(mp_data.sort_values("Projects", ascending=False))

elif page == "AI Investigation & Delays":
    section("AI-assisted risk screening")
    if filtered.empty:
        show_empty()
    else:
        risk_data = filtered.copy()
        try:
            from risk_engine import run_risk_engine
            risk_result = run_risk_engine(risk_data.copy())
            if isinstance(risk_result, pd.DataFrame):
                risk_data = risk_result.copy()
            st.success("Risk engine executed successfully.")
        except Exception as e:
            st.warning(
                "The optional risk_engine.py could not run. Basic screening is shown instead. "
                f"Technical detail: {e}"
            )

        if "RISK_SCORE" not in risk_data.columns:
            risk_data["RISK_SCORE"] = 0
            risk_data["RISK_EVIDENCE"] = ""
            risk_data["RISK_LEVEL"] = "Review"
            sanction_median = risk_data["SANCTION_AMOUNT"].median()
            risk_data.loc[
                (risk_data["SANCTION_AMOUNT"] > 0) &
                (risk_data["SANCTION_AMOUNT"] > sanction_median * 2),
                "RISK_SCORE"
            ] += 20
            risk_data.loc[
                risk_data["SANCTION_AMOUNT"] == 0, "RISK_SCORE"
            ] += 10
            risk_data.loc[
                risk_data["PROJECT_DESCRIPTION"].str.len() < 10, "RISK_SCORE"
            ] += 15
            risk_data["RISK_LEVEL"] = risk_data["RISK_SCORE"].apply(
                lambda x: "High" if x >= 40 else "Medium" if x >= 20 else "Low"
            )
            risk_data["RISK_EVIDENCE"] = risk_data.apply(
                lambda r: "; ".join(
                    reason for reason, condition in [
                        ("Unusually high sanctioned amount", r["SANCTION_AMOUNT"] > sanction_median * 2 if pd.notna(sanction_median) else False),
                        ("No sanctioned amount recorded", r["SANCTION_AMOUNT"] == 0),
                        ("Very short project description", len(str(r["PROJECT_DESCRIPTION"])) < 10)
                    ] if condition
                ) or "No basic screening indicator",
                axis=1
            )

        high = int((risk_data["RISK_LEVEL"].astype(str).str.lower() == "high").sum())
        medium = int((risk_data["RISK_LEVEL"].astype(str).str.lower() == "medium").sum())
        low = len(risk_data) - high - medium

        a, b, c = st.columns(3)
        a.metric("High review priority", high)
        b.metric("Medium review priority", medium)
        c.metric("Low review priority", low)

        fig = px.histogram(
            risk_data, x="RISK_LEVEL", color="RISK_LEVEL",
            title="Risk review priority distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Risk register")
        risk_cols = [
            "PROJECT_ID", "PROJECT_DESCRIPTION", "MP_NAME",
            "CONSTITUENCY", "DISTRICT", "STATUS",
            "SANCTION_AMOUNT", "RISK_SCORE", "RISK_LEVEL", "RISK_EVIDENCE"
        ]
        show_table(risk_data, [c for c in risk_cols if c in risk_data.columns])
        download_csv(risk_data, "mplads_risk_screening.csv", "Download risk register")

        st.markdown(
            '<div class="info-strip">Risk screening identifies records for human review. '
            'A flag is not proof of fraud, misconduct or irregularity.</div>',
            unsafe_allow_html=True
        )

elif page == "Project Explorer":
    section("Search and explore individual projects")
    if filtered.empty:
        show_empty()
    else:
        search_text = st.text_input(
            "Search by project description, ID, MP, constituency or district"
        )
        explorer = filtered.copy()
        if search_text.strip():
            mask = explorer.astype(str).apply(
                lambda col: col.str.contains(search_text, case=False, na=False)
            ).any(axis=1)
            explorer = explorer[mask]

        status_pick = st.selectbox(
            "Filter project status",
            ["All"] + safe_unique(explorer["STATUS_GROUP"])
        )
        if status_pick != "All":
            explorer = explorer[explorer["STATUS_GROUP"] == status_pick]

        st.metric("Matching projects", f"{len(explorer):,}")
        show_table(
            explorer,
            ["PROJECT_ID", "PROJECT_DESCRIPTION", "MP_NAME",
             "CONSTITUENCY", "DISTRICT", "STATUS",
             "RECOMMENDED_AMOUNT", "SANCTION_AMOUNT", "EXPENDITURE"]
        )

        if not explorer.empty:
            selected_id = st.selectbox(
                "Inspect a project",
                explorer["PROJECT_ID"].astype(str).tolist()
            )
            record = explorer[explorer["PROJECT_ID"].astype(str) == selected_id].iloc[0]
            st.markdown("#### Project details")
            st.write("**Description:**", record["PROJECT_DESCRIPTION"])
            x1, x2, x3 = st.columns(3)
            x1.metric("Recommended", money(record["RECOMMENDED_AMOUNT"]))
            x2.metric("Sanctioned", money(record["SANCTION_AMOUNT"]))
            x3.metric("Expenditure", money(record["EXPENDITURE"]))
            st.write("**MP:**", record["MP_NAME"])
            st.write("**Constituency:**", record["CONSTITUENCY"])
            st.write("**District:**", record["DISTRICT"])
            st.write("**Status:**", record["STATUS"])

elif page == "Infrastructure Gallery":
    section("Infrastructure reference gallery")
    gallery = [
        ("Road construction", "https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=1000"),
        ("Bridge construction", "https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=1000"),
        ("Government buildings", "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1000"),
        ("Rural infrastructure", "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1000"),
        ("Urban infrastructure", "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=1000"),
        ("Road paving and resurfacing", "https://images.unsplash.com/photo-1545459720-aac8509eb02e?w=1000"),
        ("Bridge deck construction", "https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=1000"),
        ("School and public facilities", "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=1000"),
        ("Civic works and site development", "https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=1000")
    ]
    st.caption("These are illustrative reference photographs, not verified images of specific MPLADS works.")
    for start in range(0, len(gallery), 3):
        cols = st.columns(3)
        for col, (caption, url) in zip(cols, gallery[start:start+3]):
            with col:
                st.image(url, use_container_width=True)
                st.markdown(f"**{caption}**")

elif page == "Project Evidence & Progress":
    section("Project evidence and progress register")
    if filtered.empty:
        show_empty()
    else:
        st.markdown(
            '<div class="info-strip">This page lets you prepare a local evidence register. '
            'Uploaded photos are not permanently stored unless you connect a database or file store.</div>',
            unsafe_allow_html=True
        )
        evidence_project = st.selectbox(
            "Select project",
            filtered["PROJECT_ID"].astype(str).tolist(),
            key="evidence_project"
        )
        evidence_record = filtered[
            filtered["PROJECT_ID"].astype(str) == evidence_project
        ].iloc[0]
        st.write("**Selected work:**", evidence_record["PROJECT_DESCRIPTION"])
        evidence_photo = st.file_uploader(
            "Upload progress photograph",
            type=["jpg", "jpeg", "png"],
            key="evidence_photo"
        )
        progress_note = st.text_area("Progress note")
        progress_stage = st.selectbox(
            "Progress stage",
            ["Not started", "In progress", "Near completion", "Completed", "Needs inspection"]
        )
        if evidence_photo:
            st.image(evidence_photo, caption="Uploaded progress evidence", width=450)

        if st.button("Prepare progress record", type="primary"):
            row = pd.DataFrame([{
                "PROJECT_ID": evidence_project,
                "PROJECT_DESCRIPTION": evidence_record["PROJECT_DESCRIPTION"],
                "PROGRESS_STAGE": progress_stage,
                "PROGRESS_NOTE": progress_note,
                "PHOTO_FILENAME": evidence_photo.name if evidence_photo else "Not supplied"
            }])
            st.session_state["last_progress_record"] = row
            st.success("Progress record prepared. Download it below to save a copy.")

        if "last_progress_record" in st.session_state:
            download_csv(
                st.session_state["last_progress_record"],
                "mplads_progress_record.csv",
                "Download progress record"
            )
# ============================================================
# PART 5 — REPORTS, CITIZEN FEEDBACK, DATA QUALITY AND CHATGPT
# ============================================================

elif page == "Reports Centre":
    section("Reports and downloadable registers")
    if filtered.empty:
        show_empty()
    else:
        st.write("Generate downloadable reports from the current dashboard filters.")
        report_type = st.selectbox(
            "Choose report",
            [
                "Complete project register",
                "Financial register",
                "Completed projects",
                "Pending and recommended projects",
                "District summary",
                "Constituency summary"
            ]
        )

        if report_type == "Complete project register":
            report = filtered.copy()
        elif report_type == "Financial register":
            cols = [
                "PROJECT_ID", "PROJECT_DESCRIPTION", "MP_NAME", "CONSTITUENCY",
                "DISTRICT", "RECOMMENDED_AMOUNT", "SANCTION_AMOUNT",
                "EXPENDITURE", "BALANCE_AMOUNT", "UTILISATION_PERCENT"
            ]
            report = filtered[[c for c in cols if c in filtered.columns]].copy()
        elif report_type == "Completed projects":
            report = filtered[filtered["STATUS_GROUP"] == "Completed"].copy()
        elif report_type == "Pending and recommended projects":
            report = filtered[
                filtered["STATUS_GROUP"].isin(["Recommended", "Sanctioned"])
            ].copy()
        elif report_type == "District summary":
            report = filtered.groupby("DISTRICT", as_index=False).agg(
                Projects=("PROJECT_ID", "count"),
                Sanctioned=("SANCTION_AMOUNT", "sum"),
                Expenditure=("EXPENDITURE", "sum")
            )
        else:
            report = filtered.groupby("CONSTITUENCY", as_index=False).agg(
                Projects=("PROJECT_ID", "count"),
                Recommended=("RECOMMENDED_AMOUNT", "sum"),
                Sanctioned=("SANCTION_AMOUNT", "sum"),
                Expenditure=("EXPENDITURE", "sum")
            )

        st.metric("Rows in selected report", f"{len(report):,}")
        show_table(report, height=400)
        download_csv(report, "karnataka_mplads_report.csv", "Download selected report")

        st.markdown("#### Download all current filtered records")
        download_csv(filtered, "karnataka_mplads_filtered_data.csv", "Download filtered project data")

elif page == "Citizen Feedback":
    section("Citizen feedback and grievance intake")
    st.markdown(
        '<div class="info-strip">This is a demonstration intake form. '
        'It does not submit a complaint to a government office. '
        'The submitted record can be downloaded for review.</div>',
        unsafe_allow_html=True
    )

    with st.form("citizen_feedback_form", clear_on_submit=True):
        feedback_name = st.text_input("Name (optional)")
        feedback_contact = st.text_input("Contact details (optional)")
        feedback_district = st.text_input("District / location")
        feedback_project = st.text_input("Project ID (if known)")
        feedback_type = st.selectbox(
            "Feedback category",
            ["Work quality", "Work delay", "Incomplete work",
             "Public safety", "Incorrect project information", "Other"]
        )
        feedback_text = st.text_area("Describe your feedback")
        consent = st.checkbox("I confirm that the information supplied is accurate.")
        submitted = st.form_submit_button("Prepare feedback record")

    if submitted:
        if not feedback_text.strip():
            st.error("Please enter a feedback description.")
        elif not consent:
            st.error("Please confirm the information before preparing the record.")
        else:
            feedback_row = pd.DataFrame([{
                "NAME": feedback_name,
                "CONTACT": feedback_contact,
                "DISTRICT": feedback_district,
                "PROJECT_ID": feedback_project,
                "CATEGORY": feedback_type,
                "FEEDBACK": feedback_text,
                "SUBMISSION_DATE": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
            }])
            st.session_state["last_feedback"] = feedback_row
            st.success("Feedback record prepared. Download it to save a copy.")

    if "last_feedback" in st.session_state:
        download_csv(
            st.session_state["last_feedback"],
            "citizen_feedback_record.csv",
            "Download feedback record"
        )

elif page == "Data Quality & AI Assistant":
    section("Data quality and validation")
    if filtered.empty:
        show_empty()
    else:
        quality_checks = [
            ("Missing project description", filtered["PROJECT_DESCRIPTION"].isin(["Unknown", "", "nan"]).sum()),
            ("Missing MP name", filtered["MP_NAME"].isin(["Unknown", "", "nan"]).sum()),
            ("Missing constituency", filtered["CONSTITUENCY"].isin(["Unknown", "", "nan"]).sum()),
            ("Missing district", filtered["DISTRICT"].isin(["Unknown", "", "nan"]).sum()),
            ("Missing sanctioned amount", (filtered["SANCTION_AMOUNT"] <= 0).sum()),
            ("Missing project coordinates", filtered[["LATITUDE", "LONGITUDE"]].isna().any(axis=1).sum()),
            ("Negative expenditure", (filtered["EXPENDITURE"] < 0).sum())
        ]
        quality_df = pd.DataFrame(quality_checks, columns=["Validation check", "Records"])
        q1, q2, q3 = st.columns(3)
        q1.metric("Records checked", f"{len(filtered):,}")
        q2.metric("Missing district", f"{quality_checks[3][1]:,}")
        q3.metric("Missing coordinates", f"{quality_checks[5][1]:,}")
        show_table(quality_df)

        st.markdown("#### Duplicate project identifiers")
        duplicate_count = (
            filtered["PROJECT_ID"].duplicated(keep=False).sum()
        )
        st.metric("Rows with repeated project ID", f"{duplicate_count:,}")

        st.markdown("#### Data-quality export")
        download_csv(quality_df, "mplads_data_quality_report.csv", "Download data-quality report")

    st.markdown("---")
    section("ChatGPT-powered MPLADS assistant")

    st.markdown(
        '<div class="info-strip">Ask questions about the currently filtered project records. '
        'The assistant receives a limited summary of your dashboard data, not your API key.</div>',
        unsafe_allow_html=True
    )

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    for chat_item in st.session_state["chat_history"]:
        with st.chat_message(chat_item["role"]):
            st.markdown(chat_item["content"])

    question = st.chat_input(
        "Ask about projects, sanctions, expenditure, constituencies or delays..."
    )

    if question:
        st.session_state["chat_history"].append({
            "role": "user", "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Build a compact factual context from the current filtered data.
        if filtered.empty:
            data_context = "No project rows are currently available."
        else:
            status_summary = (
                filtered["STATUS_GROUP"].value_counts().to_dict()
            )
            top_const_summary = (
                filtered.groupby("CONSTITUENCY")["PROJECT_ID"]
                .count().sort_values(ascending=False).head(10).to_dict()
            )
            top_district_summary = (
                filtered.groupby("DISTRICT")["PROJECT_ID"]
                .count().sort_values(ascending=False).head(10).to_dict()
            )

            sample_cols = [
                "PROJECT_ID", "PROJECT_DESCRIPTION", "MP_NAME",
                "CONSTITUENCY", "DISTRICT", "STATUS",
                "SANCTION_AMOUNT", "EXPENDITURE"
            ]
            sample = filtered[
                [c for c in sample_cols if c in filtered.columns]
            ].head(35).fillna("").to_dict(orient="records")

            data_context = f"""
            Current filtered dashboard records: {len(filtered)}
            Recommended amount total: {total_recommended}
            Sanctioned amount total: {total_sanctioned}
            Expenditure total: {total_expenditure}
            Balance amount: {total_balance}
            Status counts: {status_summary}
            Top constituencies by project count: {top_const_summary}
            Top districts by project count: {top_district_summary}
            Sample project records (maximum 35): {sample}
            """

        api_key = None
        try:
            api_key = st.secrets.get("OPENAI_API_KEY")
        except Exception:
            api_key = os.environ.get("OPENAI_API_KEY")

        model_name = "gpt-4o-mini"
        try:
            model_name = st.secrets.get("OPENAI_MODEL", model_name)
        except Exception:
            model_name = os.environ.get("OPENAI_MODEL", model_name)

        answer = None

        if api_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key)
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a careful Karnataka MPLADS project-data assistant. "
                                "Answer in clear, simple language. Use only the supplied "
                                "dashboard context for project-specific facts. Never invent "
                                "district counts, project locations, GPS coordinates, "
                                "expenditure, dates or official decisions. If information is "
                                "missing, say it is not available in the uploaded data. "
                                "Treat risk indicators as reasons for human review, not proof "
                                "of wrongdoing. Explain calculations when useful."
                            )
                        },
                        {
                            "role": "user",
                            "content": (
                                "Dashboard data context:\n" + data_context +
                                "\n\nUser question:\n" + question
                            )
                        }
                    ],
                    temperature=0.2
                )
                answer = response.choices[0].message.content
            except Exception as e:
                answer = (
                    "I could not connect to the OpenAI API. Check your API key, "
                    "API billing and internet connection. Technical detail: " + str(e)
                )
        else:
            answer = (
                "ChatGPT API is not configured yet. Add OPENAI_API_KEY in "
                "Streamlit → Manage app → Settings → Secrets. "
                "Meanwhile, here is a basic summary from the dashboard: "
                f"{len(filtered)} projects are currently in view; "
                f"{completed_count} are marked completed, "
                f"{sanctioned_count} sanctioned and "
                f"{recommended_count} recommended. "
                f"The total sanctioned amount is {money(total_sanctioned)} "
                f"and recorded expenditure is {money(total_expenditure)}. "
                "For conversational AI answers, configure the OpenAI API key."
            )

        with st.chat_message("assistant"):
            st.markdown(answer)

        st.session_state["chat_history"].append({
            "role": "assistant", "content": answer
        })

    if st.session_state["chat_history"]:
        if st.button("Clear assistant conversation"):
            st.session_state["chat_history"] = []
            st.rerun()

# ============================================================
# END OF APP
# ============================================================

st.sidebar.markdown("---")
st.sidebar.caption("Prototype for project monitoring and analysis.")
st.sidebar.caption("Figures depend on the uploaded source datasets.")

























