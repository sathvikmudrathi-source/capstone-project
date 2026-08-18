import os
import pandas as pd
from app import app, db, Crime, normalize_record

CSV_PATH = os.path.join(os.path.dirname(__file__), "data", "chicago_crime_dataset.csv")

if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(
        "Put chicago_crime_dataset.csv in the project's data/ folder before running seed_db.py"
    )

with app.app_context():
    db.drop_all()
    db.create_all()

    df = pd.read_csv(CSV_PATH)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if df["date"].isna().any():
        raise ValueError("The CSV contains invalid dates.")

    df["primary_type"] = df["primary_type"].astype(str).str.strip().str.upper()

    for rec in df.where(pd.notna(df), None).to_dict(orient="records"):
        db.session.add(Crime(**normalize_record(rec)))

    db.session.commit()
    print(f"Loaded {len(df)} records into the main database.")
