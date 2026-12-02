Karnataka MPLADS Streamlit dashboard

Upload these three files to the ROOT of your existing GitHub repository:
1. app.py
2. risk_engine.py
3. requirements.txt

Keep your existing CSV files in the repository root:
- mplads_recommended.csv
- mplads_sanctioned.csv
- mplads_completed.csv

Do not upload app(2).py as the Streamlit main file. In Streamlit Community Cloud, set Main file path to app.py.

Optional files:
- mplads_district_mapping.csv (must contain WORK_RECOMMENDATION_DTL_ID and DISTRICT)
- Karnataka district GeoJSON (upload through the dashboard sidebar)

The three source CSVs currently do not contain verified district or GPS coordinates. Do not infer district or GPS values.
