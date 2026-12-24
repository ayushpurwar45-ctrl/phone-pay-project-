# PhonePe Pulse — Data Visualization & Exploration

A Streamlit dashboard built from the six supplied PhonePe Pulse CSV datasets.

## Included
- Interactive dashboard with 11 sidebar dropdown controls (exceeds the required 10).
- KPI cards for transactions, transaction value, registered users and average transaction value.
- Transaction category, quarterly trend, state, district and mobile-brand analysis.
- India geographic overview using approximate state-centroid markers.
- Business insight summaries and downloadable source datasets.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Run: `pip install -r requirements.txt`
4. Run: `streamlit run app.py`
5. Open the local URL printed by Streamlit (usually http://localhost:8501).

## Publish a shareable submission URL (Streamlit Community Cloud)
1. Create a GitHub repository and upload this entire project folder.
2. Visit https://share.streamlit.io/ and sign in with GitHub.
3. Choose the repository, branch, and `app.py` as the main file.
4. Deploy. Streamlit will provide a public app URL to paste into your project submission.

## Data notes
The app uses the six supplied CSVs:
`map_transaction.csv`, `top_transaction.csv`, `aggregated_user.csv`,
`map_user.csv`, `aggregated_transaction.csv`, and `top_user.csv`.

The `Unnamed: 0` export index column has been removed. State map markers use approximate state-centroid coordinates; the underlying values are aggregated from the provided district records. The project does not claim to be connected to a continuously updating PhonePe API.
