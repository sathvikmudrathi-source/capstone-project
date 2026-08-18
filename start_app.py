import os
import sys
import time
import subprocess
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "data" / "chicago_crime_dataset.csv"

def open_browser():
    time.sleep(2)
    webbrowser.open("http://127.0.0.1:5000")

def main():
    # Install dependencies only when requested by the launcher.
    # Normal use: run this file after `pip install -r requirements.txt`.
    from app import app, create_database

    create_database()

    # If the user's original CSV is present and the database is empty,
    # seed it automatically.
    with app.app_context():
        from app import db, Crime
        if CSV.exists() and Crime.query.count() == 0:
            import pandas as pd
            from app import clean_record

            df = pd.read_csv(CSV)
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            if df["date"].isna().any():
                raise ValueError("The supplied CSV contains invalid dates.")
            df["primary_type"] = df["primary_type"].astype(str).str.strip().str.upper()

            for rec in df.where(pd.notna(df), None).to_dict(orient="records"):
                db.session.add(Crime(**clean_record(rec)))
            db.session.commit()
            print(f"Loaded {len(df)} records from {CSV}")

    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host="127.0.0.1", port=5000, debug=False)

if __name__ == "__main__":
    main()
