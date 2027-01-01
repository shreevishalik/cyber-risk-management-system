# NovaRisk — Cybersecurity Risk Assessment & Management System

A local, portfolio-grade Governance, Risk & Compliance (GRC) web application built for **NovaCart Retail Ltd.** — a fictional mid-sized e-commerce company that stores customer profiles, delivery addresses, order histories, and payment processor tokens.

> **Fictional Data Notice:** All company names, risk entries, asset details, owners, and assessment figures in this project are **100% fictional** and created strictly for educational and portfolio demonstration purposes.

---

## Features

- **Cinematic Home Landing Page:** Full-screen dark crimson hero with original cyber-guardian artwork, live SQLite counts (Total, High, and Open risks), feature cards, and the `Identify > Assess > Treat > Monitor > Report` workflow.
- **Executive Dashboard:** Live KPI cards, interactive **5×5 Likelihood × Impact Risk Matrix** (toggleable between Inherent and Residual views), severity and category distribution charts, inherent vs residual score-reduction dumbbell chart, and Top 5 Priority Risks table.
- **Searchable Risk Register:** Free-text search across IDs, titles, descriptions, assets, threats, vulnerabilities, controls, and owners, combined with multi-select filters (`Level`, `Category`, `NIST CSF 2.0`, `Status`, `Treatment`) and a full **Risk Inspector** panel.
- **Risk Lifecycle Management (CRUD):** Add, edit, and delete risks with live score previews, plain-English input validation, and a two-step delete confirmation prompt.
- **Excel Export (`.xlsx`):** Google Sheets–compatible workbook built with `openpyxl`, featuring colour-coded levels, frozen headers, auto-filters, a summary sheet, and **formula-injection escaping**.
- **Word Assessment Report (`.docx`):** Editable executive report generated live from SQLite with cover notice, executive summary, scope, methodology, colour-coded 5×5 Inherent & Residual matrices, landscape risk register, Top 5 spotlights, recommendations, and conclusion.

---

## Tech Stack

- **Python 3** (virtual environment `.venv`)
- **Streamlit** — web console & landing page UI
- **SQLite (`sqlite3`)** — built-in local database
- **pandas** — tabular manipulation & styling
- **Plotly** — interactive 5×5 heatmap and charts
- **openpyxl** — Excel (`.xlsx`) export
- **python-docx** — Word (`.docx`) report generation
- **pytest** — automated unit testing

No paid services, no API keys, and no external backend required.

---

## Project Structure

```text
cyber-risk-management-system/
├── app.py                  # Streamlit entry point, query-param routing & sidebar
├── config.py               # Constants, dropdowns, NIST CSF 2.0 functions, palettes
├── scoring.py              # Pure risk scoring logic (single source of truth)
├── database.py             # SQLite schema, parameterised CRUD queries & validation
├── seed_data.py            # 18 realistic fictional starter risks
├── export_excel.py         # openpyxl export with formula-injection escaping
├── export_word.py          # python-docx executive assessment report generator
├── assets/
│   └── cyber_guardian.png  # Original transparent hero artwork
├── .streamlit/
│   └── config.toml         # Dark crimson theme configuration
├── ui/
│   ├── theme.py            # Design system, CSS, badges & dark Plotly styling
│   ├── landing.py          # Full-screen Home landing page
│   ├── dashboard.py        # Overview KPIs, 5×5 matrix & Plotly charts
│   ├── register.py         # Searchable/filterable register & Risk Inspector
│   ├── forms.py            # Add / Edit / Delete forms with confirmation
│   └── exports.py          # Excel & Word download screen
├── tests/
│   ├── test_scoring.py
│   ├── test_database.py
│   ├── test_register_filters.py
│   ├── test_dashboard.py
│   └── test_exports.py
├── data/                   # Created at runtime: SQLite DB (gitignored)
├── exports/                # Optional local exports folder (gitignored)
├── requirements.txt
└── .gitignore
```

---

## Setup & Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/shreevishalik/cyber-risk-management-system.git
cd cyber-risk-management-system
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Launch the app
```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. On first launch, it automatically creates `data/risk_register.db` and seeds the 18 fictional starter risks.

---

## Where & How to Check Your Database and Files

| What | Location | How to Inspect |
|---|---|---|
| **SQLite Database** | `data/risk_register.db` | Created automatically on first run (gitignored). Inspect with Python or **DB Browser for SQLite**. |
| **Table Schema & Data** | Table `risks` inside `data/risk_register.db` | Run the quick Python command below to print rows and counts. |
| **Downloaded Reports** | Your browser's `Downloads` folder | Clicking **Download Excel Register** or **Download Word Report** generates fresh files from live DB data. |
| **App Logs** | Terminal running `streamlit run app.py` | Shows live HTTP port, warnings, or Python tracebacks. |
| **Hero Artwork** | `assets/cyber_guardian.png` | Embedded locally as a base64 data URI so it works offline. |

### Quick Python Command to Inspect the Database
```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; conn = sqlite3.connect('data/risk_register.db'); print('Total rows:', conn.execute('SELECT COUNT(*) FROM risks').fetchone()[0]); print('\n'.join(str(r) for r in conn.execute('SELECT risk_code, title, likelihood, impact, status FROM risks ORDER BY risk_code').fetchall()))"
```

### How to Reset Back to the Original 18 Starter Risks
1. Stop Streamlit (`Ctrl + C`).
2. Delete `data/risk_register.db`.
3. Run `streamlit run app.py` again — it recreates and reseeds the 18 risks automatically.

---

## Running Tests

```bash
pytest -v
```

Tests verify:
- Exact scoring boundaries (`1–4`, `5–12`, `15–25`), invalid/impossible scores (`13`, `14`), and type safety
- Database CRUD lifecycle, idempotent seeding, validation errors, and SQL injection resistance
- Risk register text search and multi-filter combinations
- Dashboard 5×5 matrix bucketing and Top 5 sorting
- Excel formula-injection escaping, sheet structure, colour fills, and Word live-data report sections

---

## Risk Scoring Methodology

Every score and risk level is **calculated in code** inside `scoring.py` and never stored in SQLite or typed by hand:

```text
Score = Likelihood × Impact
```

| Risk Level | Score Range | Meaning |
|---|---|---|
| **Low** | `1–4` | Minor exposure; monitor or formally accept |
| **Medium** | `5–12` | Moderate exposure; apply planned controls and review regularly |
| **High** | `15–25` | Priority exposure; mitigate urgently with close oversight |

*(Multiplying two whole numbers from `1` to `5` never produces `13` or `14`, so every valid product maps cleanly into one of the three bands.)*

### NIST CSF 2.0 Mapping
Each risk is mapped to its primary official **NIST Cybersecurity Framework (CSF) 2.0 Function** (`Govern`, `Identify`, `Protect`, `Detect`, `Respond`, or `Recover`) at the **Function level only**. No specific control IDs are invented.

---

## Deploying to Streamlit Community Cloud (Free)

1. Ensure all changes are pushed to your GitHub `main` branch.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Click **New app**, select `shreevishalik/cyber-risk-management-system`, branch `main`, and main file `app.py`.
4. Click **Deploy** (no secrets or API keys needed).

> **Note on cloud storage:** Streamlit Community Cloud uses ephemeral container storage. If the app sleeps or restarts, `data/risk_register.db` resets cleanly to the 18 starter risks.

---

## Security & Engineering Decisions

- **Single source of truth for scoring:** SQLite stores only raw ratings (`likelihood`, `impact`, `residual_likelihood`, `residual_impact`). Scores and levels are always recalculated on read so stale values cannot exist.
- **SQL injection prevention:** Every query in `database.py` uses parameterised placeholders (`?`).
- **Excel formula-injection protection:** `export_excel.py` escapes any text value starting with `=`, `+`, `-`, `@`, `\t`, or `\r` with a leading `'` and writes the cell as plain text (`data_type = "s"`).
- **Safe HTML rendering:** All custom HTML helpers in `ui/theme.py` and UI views escape user-entered values via `html.escape()`.
- **Two-step delete confirmation:** Records cannot be deleted with a single misclick.

---

## Screenshots

Add screenshots captured from your running app into `docs/screenshots/` and update the links below:

| View | Screenshot |
|---|---|
| Home Landing Page | `docs/screenshots/landing.png` *(placeholder)* |
| Executive Dashboard & 5×5 Matrix | `docs/screenshots/dashboard.png` *(placeholder)* |
| Risk Register & Inspector | `docs/screenshots/register.png` *(placeholder)* |
| Manage Risks (Add / Edit / Delete) | `docs/screenshots/manage_risks.png` *(placeholder)* |
| Reports & Exports | `docs/screenshots/exports.png` *(placeholder)* |

---

## Licence & Disclaimer

Built as an educational cybersecurity portfolio project. All data is fictional.
