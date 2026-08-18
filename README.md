# Chicago Crime Capstone Web Application

## What this implements

Exactly 5 frontend tabs:

1. **Tab 1 — Data & CRUD**
   - Upload the main `chicago_crime_dataset.csv`
   - Create records
   - Read/list records
   - Update records
   - Delete records
   - Every CRUD/upload operation writes to the same SQLAlchemy database

2. **Tab 2 — Use Case 1**
   - Static data-cleaning outputs and insights from the supplied Use Case 1 documentation/notebook

3. **Tab 3 — Use Case 2**
   - Static graphs and insights

4. **Tab 4 — Use Case 3**
   - Static graphs and statistical insights

5. **Tab 5 — Use Case 4**
   - Static SQLite/SQL reporting graph and database objects

## Database

The project uses SQLite by default.

To use MySQL instead, set:

```bash
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@HOST:3306/chicago_crime
```

Then run `python seed_db.py`.

## Setup

### 1. Create environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install

```bash
pip install -r requirements.txt
```

### 3. Put the supplied dataset here

```text
data/chicago_crime_dataset.csv
```

The project expects the same 22-column structure as the supplied dataset.

### 4. Seed the database

```bash
python seed_db.py
```

This creates the `crime` table and loads the supplied records.

### 5. Start Flask

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## REST API

```text
GET    /api/health
GET    /api/crimes
GET    /api/crimes/<id>
POST   /api/crimes
PUT    /api/crimes/<id>
DELETE /api/crimes/<id>
POST   /api/upload
```

## CRUD behavior

- **Create:** Tab 1 → Add Crime → Save
- **Read:** records are listed in Tab 1
- **Update:** Edit button → Save
- **Delete:** Delete button → confirm
- **Upload:** CSV upload performs an ID-based upsert into the same database

## Important capstone design choice

Tabs 2–5 are intentionally **static**, exactly as requested. They do not change when CRUD data changes.

Tab 1 is the dynamic portion connected to the main database and REST API.


## Direct launch

### Windows

1. Put `chicago_crime_dataset.csv` in `data/`.
2. Double-click:

```text
START_WINDOWS.bat
```

The launcher creates the virtual environment, installs requirements, starts Flask, and opens the browser at:

```text
http://127.0.0.1:5000
```

### macOS / Linux

Put the CSV in `data/` and run:

```bash
./START_MAC_LINUX.sh
```

The browser is opened automatically.

### Important

The original CSV must be placed in `data/chicago_crime_dataset.csv` because the attached CSV could not be bundled automatically into this runtime package. The application itself and the static Use Case graph outputs are included.

## Deploy publicly

This repository is prepared for a Flask web-service deployment on Render. Render's
current Flask quickstart uses `pip install -r requirements.txt` as the build command
and Gunicorn as the production start command. Set `DATABASE_URL` to your MySQL
connection string in the service's environment variables. The app defaults to SQLite
when that variable is absent.

After deployment:
1. Open the generated HTTPS app URL.
2. Go to **Tab 1 — Data & CRUD**.
3. Upload `chicago_crime_dataset.csv`.
4. Use Create / Read / Update / Delete to modify the main database.
5. Tabs 2–5 display the static Use Case outputs and graph screenshots.

For a deployed multi-user database, use MySQL through `DATABASE_URL` rather than
relying on an ephemeral local SQLite file.
