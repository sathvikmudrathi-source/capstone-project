import os
from datetime import datetime

import pandas as pd
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(ROOT_DIR, "data")
INSTANCE_DIR = os.path.join(ROOT_DIR, "instance")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(INSTANCE_DIR, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# SQLite is the default required fallback.
# For MySQL, set DATABASE_URL, e.g.
# mysql+pymysql://root:password@localhost:3306/chicago_crime
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "sqlite:///" + os.path.join(INSTANCE_DIR, "chicago_crime.db")
)

db = SQLAlchemy(app)

class Crime(db.Model):
    __tablename__ = "crime"

    id = db.Column(db.Integer, primary_key=True)
    case_number = db.Column(db.String(64), nullable=False, unique=True, index=True)
    date = db.Column(db.DateTime, nullable=False, index=True)
    block = db.Column(db.String(160))
    iucr_code = db.Column(db.Integer)
    primary_type = db.Column(db.String(80), nullable=False, index=True)
    description = db.Column(db.String(255))
    location_desc = db.Column(db.String(255))
    arrest = db.Column(db.Boolean, default=False, nullable=False)
    domestic = db.Column(db.Boolean, default=False, nullable=False)
    beat_num = db.Column(db.Integer)
    district_code = db.Column(db.Integer)
    ward_no = db.Column(db.Float)
    community_code = db.Column(db.Float, index=True)
    fbi_code = db.Column(db.String(20))
    x_coordinate = db.Column(db.Float)
    y_coordinate = db.Column(db.Float)
    year = db.Column(db.Integer, index=True)
    date_of_update = db.Column(db.DateTime)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    location = db.Column(db.String(160))

    def as_dict(self):
        return {
            "id": self.id,
            "case_number": self.case_number,
            "date": self.date.isoformat(sep=" ") if self.date else None,
            "block": self.block,
            "iucr_code": self.iucr_code,
            "primary_type": self.primary_type,
            "description": self.description,
            "location_desc": self.location_desc,
            "arrest": bool(self.arrest),
            "domestic": bool(self.domestic),
            "beat_num": self.beat_num,
            "district_code": self.district_code,
            "ward_no": self.ward_no,
            "community_code": self.community_code,
            "fbi_code": self.fbi_code,
            "x_coordinate": self.x_coordinate,
            "y_coordinate": self.y_coordinate,
            "year": self.year,
            "date_of_update": self.date_of_update.isoformat(sep=" ") if self.date_of_update else None,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "location": self.location,
        }

INTEGER_FIELDS = {"id", "iucr_code", "beat_num", "district_code", "year"}
FLOAT_FIELDS = {"ward_no", "community_code", "x_coordinate", "y_coordinate", "latitude", "longitude"}
BOOLEAN_FIELDS = {"arrest", "domestic"}
DATETIME_FIELDS = {"date", "date_of_update"}

def parse_bool(v):
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in {"true", "1", "yes", "y"}:
        return True
    if s in {"false", "0", "no", "n", "", "nan", "none"}:
        return False
    raise ValueError(f"Invalid boolean value: {v}")

def parse_datetime(v):
    if v in (None, "", "null", "None"):
        return None
    return pd.to_datetime(v, errors="raise").to_pydatetime()

def normalize_record(data, required=True):
    allowed = {c.name for c in Crime.__table__.columns}
    clean = {k: v for k, v in (data or {}).items() if k in allowed}

    if "case_number" in clean and clean["case_number"] is not None:
        clean["case_number"] = str(clean["case_number"]).strip()
    if "primary_type" in clean and clean["primary_type"] is not None:
        clean["primary_type"] = str(clean["primary_type"]).strip().upper()

    for f in INTEGER_FIELDS:
        if f in clean and clean[f] not in (None, ""):
            clean[f] = int(float(clean[f]))

    for f in FLOAT_FIELDS:
        if f in clean and clean[f] not in (None, ""):
            clean[f] = float(clean[f])

    for f in BOOLEAN_FIELDS:
        if f in clean:
            clean[f] = parse_bool(clean[f])

    for f in DATETIME_FIELDS:
        if f in clean:
            clean[f] = parse_datetime(clean[f])

    if clean.get("date") is not None and not clean.get("year"):
        clean["year"] = clean["date"].year

    if required:
        missing = [f for f in ("case_number", "date", "primary_type") if not clean.get(f)]
        if missing:
            raise ValueError("Missing required fields: " + ", ".join(missing))

    return clean

# ---------- Frontend ----------
@app.get("/")
def dashboard():
    return render_template("index.html")

# ---------- REST API ----------
@app.get("/api/health")
def api_health():
    return jsonify({"status": "ok", "database": app.config["SQLALCHEMY_DATABASE_URI"].split("://")[0]})

@app.get("/api/crimes")
def api_list_crimes():
    page = max(int(request.args.get("page", 1)), 1)
    per_page = min(max(int(request.args.get("per_page", 20)), 1), 100)
    search = request.args.get("search", "").strip()

    query = Crime.query
    if search:
        s = f"%{search}%"
        query = query.filter(
            db.or_(
                Crime.case_number.ilike(s),
                Crime.primary_type.ilike(s),
                Crime.description.ilike(s),
                Crime.block.ilike(s),
            )
        )

    total = query.count()
    rows = (
        query.order_by(Crime.id.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return jsonify({
        "data": [r.as_dict() for r in rows],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": max(1, (total + per_page - 1) // per_page)
    })

@app.get("/api/crimes/<int:crime_id>")
def api_get_crime(crime_id):
    row = db.session.get(Crime, crime_id)
    if not row:
        return jsonify({"error": "Crime record not found"}), 404
    return jsonify(row.as_dict())

@app.post("/api/crimes")
def api_create_crime():
    try:
        clean = normalize_record(request.get_json(force=True))
        if clean.get("id") and db.session.get(Crime, clean["id"]):
            return jsonify({"error": "ID already exists"}), 409

        # case_number is unique
        existing = Crime.query.filter_by(case_number=clean["case_number"]).first()
        if existing:
            return jsonify({"error": "case_number already exists"}), 409

        row = Crime(**clean)
        db.session.add(row)
        db.session.commit()
        return jsonify(row.as_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

@app.put("/api/crimes/<int:crime_id>")
def api_update_crime(crime_id):
    row = db.session.get(Crime, crime_id)
    if not row:
        return jsonify({"error": "Crime record not found"}), 404

    try:
        clean = normalize_record(request.get_json(force=True), required=False)
        clean.pop("id", None)

        if "case_number" in clean:
            duplicate = Crime.query.filter(
                Crime.case_number == clean["case_number"],
                Crime.id != crime_id
            ).first()
            if duplicate:
                return jsonify({"error": "case_number already belongs to another record"}), 409

        for k, v in clean.items():
            setattr(row, k, v)

        db.session.commit()
        return jsonify(row.as_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

@app.delete("/api/crimes/<int:crime_id>")
def api_delete_crime(crime_id):
    row = db.session.get(Crime, crime_id)
    if not row:
        return jsonify({"error": "Crime record not found"}), 404

    db.session.delete(row)
    db.session.commit()
    return jsonify({"message": f"Crime {crime_id} deleted successfully"})

@app.post("/api/upload")
def api_upload():
    if "file" not in request.files:
        return jsonify({"error": "No CSV file supplied"}), 400

    uploaded = request.files["file"]
    if not uploaded.filename or not uploaded.filename.lower().endswith(".csv"):
        return jsonify({"error": "Please upload a CSV file"}), 400

    try:
        df = pd.read_csv(uploaded)

        required_columns = [
            "id", "case_number", "date", "block", "iucr_code",
            "primary_type", "description", "location_desc", "arrest",
            "domestic", "beat_num", "district_code", "ward_no",
            "community_code", "fbi_code", "x_coordinate", "y_coordinate",
            "year", "date_of_update", "latitude", "longitude", "location"
        ]
        missing = [c for c in required_columns if c not in df.columns]
        if missing:
            return jsonify({
                "error": "Uploaded CSV does not match the main crime dataset format",
                "missing_columns": missing
            }), 400

        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        invalid = int(df["date"].isna().sum())
        if invalid:
            return jsonify({"error": f"{invalid} invalid date values found"}), 400

        df["primary_type"] = df["primary_type"].astype(str).str.strip().str.upper()

        inserted = 0
        updated = 0

        # Upsert by the dataset primary key: id.
        for rec in df.where(pd.notna(df), None).to_dict(orient="records"):
            clean = normalize_record(rec)
            row = db.session.get(Crime, clean["id"])

            if row:
                for k, v in clean.items():
                    setattr(row, k, v)
                updated += 1
            else:
                db.session.add(Crime(**clean))
                inserted += 1

        db.session.commit()

        return jsonify({
            "message": "Upload applied to the main database",
            "rows_received": len(df),
            "inserted": inserted,
            "updated": updated,
            "database": app.config["SQLALCHEMY_DATABASE_URI"]
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

def ensure_database():
    with app.app_context():
        db.create_all()

if __name__ == "__main__":
    ensure_database()
    app.run(debug=True, host="127.0.0.1", port=5000)
