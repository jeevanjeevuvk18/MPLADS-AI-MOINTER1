from __future__ import annotations
from pathlib import Path
import json, re, io, html, textwrap
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent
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

# Header
st.markdown('''<div class="gov-top"><div class="kicker">Government-inspired • Karnataka • Public infrastructure</div><h1>Karnataka MPLADS Infrastructure Development & Monitoring Portal</h1><p>Project lifecycle · District intelligence · Financial monitoring · Explainable risk screening</p></div>''',unsafe_allow_html=True)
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
    section("Karnataka state identity")
    identity_left, identity_right = st.columns([1, 2])
    with identity_left:
        st.image("https://commons.wikimedia.org/wiki/Special:FilePath/Seal_of_Karnataka.svg", width=125, caption="Karnataka state emblem")
    with identity_right:
        st.image("https://commons.wikimedia.org/wiki/Special:FilePath/Political_map_of_Indian_state_of_Karnataka.png", use_container_width=True, caption="Karnataka state and district reference map")

    section("Infrastructure across Karnataka")
    st.caption("Illustrative infrastructure photographs for the dashboard design. They are not evidence of specific MPLADS-funded works.")
    infrastructure_photos = [
        ("Road construction & connectivity", "Road development and improved village-to-town access", "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1200"),
        ("Bridges & transport links", "Bridge structures and public connectivity", "https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=1200"),
        ("Public buildings", "Government and community infrastructure", "https://images.unsplash.com/photo-1487958449943-2429e8be8625?w=1200"),
        ("Rural development works", "Construction activity and rural infrastructure", "https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=1200"),
        ("Urban infrastructure", "Public spaces and civic infrastructure improvements", "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200"),
    ]
    photo_cols = st.columns(2)
    for idx, (photo_title, photo_desc, photo_url) in enumerate(infrastructure_photos):
        with photo_cols[idx % 2]:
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
    ]
    for i in range(0,len(photos),2):
        c1,c2=st.columns(2)
        for col,item in zip([c1,c2],photos[i:i+2]):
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
