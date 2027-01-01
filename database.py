"""SQLite database layer for the Cybersecurity Risk Register.

All SQL statements use parameterised queries (?) so user-supplied text can
never alter the structure of a query (protecting against SQL injection).
Scores and risk levels are intentionally NOT stored in the database; they are
calculated on read via scoring.py to maintain a single source of truth.
"""

from __future__ import annotations

import re
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any, Iterator

from config import (
    DEFAULT_DB_PATH,
    NIST_CSF_FUNCTIONS,
    STATUS_OPTIONS,
    TREATMENT_OPTIONS,
)
from scoring import enrich_risk, enrich_risks, validate_rating
from seed_data import INITIAL_RISKS

REQUIRED_TEXT_FIELDS = (
    ("title", "Title"),
    ("description", "Description"),
    ("category", "Category"),
    ("asset_affected", "Asset affected"),
    ("threat", "Threat"),
    ("vulnerability", "Vulnerability"),
    ("existing_controls", "Existing controls"),
    ("recommended_controls", "Recommended controls"),
    ("owner", "Owner"),
)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS risks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_code TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    asset_affected TEXT NOT NULL,
    threat TEXT NOT NULL,
    vulnerability TEXT NOT NULL,
    likelihood INTEGER NOT NULL CHECK (likelihood BETWEEN 1 AND 5),
    impact INTEGER NOT NULL CHECK (impact BETWEEN 1 AND 5),
    existing_controls TEXT NOT NULL,
    recommended_controls TEXT NOT NULL,
    nist_function TEXT NOT NULL CHECK (
        nist_function IN ('Govern', 'Identify', 'Protect', 'Detect', 'Respond', 'Recover')
    ),
    treatment TEXT NOT NULL CHECK (
        treatment IN ('Mitigate', 'Transfer', 'Avoid', 'Accept')
    ),
    owner TEXT NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN ('Open', 'In Progress', 'Closed')
    ),
    review_date TEXT NOT NULL,
    residual_likelihood INTEGER NOT NULL CHECK (residual_likelihood BETWEEN 1 AND 5),
    residual_impact INTEGER NOT NULL CHECK (residual_impact BETWEEN 1 AND 5)
);
"""


def _resolve_db_path(db_path: Path | str | None) -> Path:
    return Path(db_path) if db_path is not None else DEFAULT_DB_PATH


@contextmanager
def get_connection(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection, commit on success, rollback on error, and close."""
    path = _resolve_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def validate_risk_data(data: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalise user-provided risk fields before saving."""
    errors: list[str] = []
    cleaned: dict[str, Any] = {}

    for key, label in REQUIRED_TEXT_FIELDS:
        raw_value = data.get(key)
        text = str(raw_value).strip() if raw_value is not None else ""
        if not text:
            errors.append(f"{label} is required.")
        cleaned[key] = text

    for rating_key, label in (
        ("likelihood", "Likelihood"),
        ("impact", "Impact"),
        ("residual_likelihood", "Residual likelihood"),
        ("residual_impact", "Residual impact"),
    ):
        try:
            cleaned[rating_key] = validate_rating(data.get(rating_key), label)
        except ValueError as exc:
            errors.append(str(exc))

    nist_function = str(data.get("nist_function", "")).strip()
    if nist_function not in NIST_CSF_FUNCTIONS:
        errors.append(
            f"NIST CSF 2.0 function must be one of: {', '.join(NIST_CSF_FUNCTIONS)}."
        )
    cleaned["nist_function"] = nist_function

    treatment = str(data.get("treatment", "")).strip()
    if treatment not in TREATMENT_OPTIONS:
        errors.append(f"Treatment must be one of: {', '.join(TREATMENT_OPTIONS)}.")
    cleaned["treatment"] = treatment

    status = str(data.get("status", "")).strip()
    if status not in STATUS_OPTIONS:
        errors.append(f"Status must be one of: {', '.join(STATUS_OPTIONS)}.")
    cleaned["status"] = status

    review_date_raw = data.get("review_date")
    if isinstance(review_date_raw, date):
        cleaned["review_date"] = review_date_raw.isoformat()
    else:
        review_date_text = str(review_date_raw or "").strip()
        try:
            parsed_date = date.fromisoformat(review_date_text)
            cleaned["review_date"] = parsed_date.isoformat()
        except ValueError:
            errors.append("Review date must be a valid date in YYYY-MM-DD format.")
            cleaned["review_date"] = review_date_text

    risk_code = data.get("risk_code")
    if risk_code is not None and str(risk_code).strip():
        cleaned["risk_code"] = str(risk_code).strip().upper()

    if errors:
        raise ValueError(" | ".join(errors))

    return cleaned


def _generate_next_risk_code(conn: sqlite3.Connection) -> str:
    """Generate the next sequential RSK-XXX identifier safely after deletions."""
    rows = conn.execute("SELECT risk_code FROM risks").fetchall()
    max_number = 0
    for row in rows:
        match = re.fullmatch(r"RSK-(\d+)", row["risk_code"])
        if match:
            max_number = max(max_number, int(match.group(1)))
    return f"RSK-{max_number + 1:03d}"


def _insert_risk_row(conn: sqlite3.Connection, cleaned: dict[str, Any]) -> int:
    risk_code = cleaned.get("risk_code") or _generate_next_risk_code(conn)
    cursor = conn.execute(
        """
        INSERT INTO risks (
            risk_code, title, description, category, asset_affected,
            threat, vulnerability, likelihood, impact,
            existing_controls, recommended_controls, nist_function,
            treatment, owner, status, review_date,
            residual_likelihood, residual_impact
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            risk_code,
            cleaned["title"],
            cleaned["description"],
            cleaned["category"],
            cleaned["asset_affected"],
            cleaned["threat"],
            cleaned["vulnerability"],
            cleaned["likelihood"],
            cleaned["impact"],
            cleaned["existing_controls"],
            cleaned["recommended_controls"],
            cleaned["nist_function"],
            cleaned["treatment"],
            cleaned["owner"],
            cleaned["status"],
            cleaned["review_date"],
            cleaned["residual_likelihood"],
            cleaned["residual_impact"],
        ),
    )
    return int(cursor.lastrowid)


def init_db(db_path: Path | str | None = None) -> None:
    """Create the risks table if it does not already exist."""
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)


def count_risks(db_path: Path | str | None = None) -> int:
    """Return the total number of risks currently stored."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS total FROM risks").fetchone()
        return int(row["total"])


def seed_if_empty(db_path: Path | str | None = None) -> int:
    """Insert the 18 fictional starter risks only when the database is empty.

    Returns the number of risks inserted (18 on first run, 0 afterwards).
    """
    init_db(db_path)
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT COUNT(*) AS total FROM risks").fetchone()["total"]
        if existing > 0:
            return 0
        for risk in INITIAL_RISKS:
            cleaned = validate_risk_data(risk)
            _insert_risk_row(conn, cleaned)
        return len(INITIAL_RISKS)


def get_all_risks(db_path: Path | str | None = None) -> list[dict[str, Any]]:
    """Fetch all risks enriched with calculated scores and levels."""
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM risks ORDER BY risk_code ASC").fetchall()
    enriched = enrich_risks([dict(row) for row in rows])
    enriched.sort(key=lambda item: (-item["score"], item["risk_code"]))
    return enriched


def get_risk_by_id(risk_id: int, db_path: Path | str | None = None) -> dict[str, Any] | None:
    """Fetch a single risk by integer ID, or None if not found."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM risks WHERE id = ?", (risk_id,)).fetchone()
    return enrich_risk(dict(row)) if row else None


def get_risk_by_code(risk_code: str, db_path: Path | str | None = None) -> dict[str, Any] | None:
    """Fetch a single risk by risk_code (e.g. RSK-001), or None if not found."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM risks WHERE risk_code = ?",
            (risk_code.strip().upper(),),
        ).fetchone()
    return enrich_risk(dict(row)) if row else None


def add_risk(data: dict[str, Any], db_path: Path | str | None = None) -> dict[str, Any]:
    """Validate and insert a new risk, returning the saved enriched record."""
    cleaned = validate_risk_data(data)
    with get_connection(db_path) as conn:
        new_id = _insert_risk_row(conn, cleaned)
    saved = get_risk_by_id(new_id, db_path=db_path)
    assert saved is not None
    return saved


def update_risk(
    risk_id: int,
    data: dict[str, Any],
    db_path: Path | str | None = None,
) -> dict[str, Any]:
    """Validate and update an existing risk by ID."""
    cleaned = validate_risk_data(data)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            UPDATE risks
            SET title = ?,
                description = ?,
                category = ?,
                asset_affected = ?,
                threat = ?,
                vulnerability = ?,
                likelihood = ?,
                impact = ?,
                existing_controls = ?,
                recommended_controls = ?,
                nist_function = ?,
                treatment = ?,
                owner = ?,
                status = ?,
                review_date = ?,
                residual_likelihood = ?,
                residual_impact = ?
            WHERE id = ?
            """,
            (
                cleaned["title"],
                cleaned["description"],
                cleaned["category"],
                cleaned["asset_affected"],
                cleaned["threat"],
                cleaned["vulnerability"],
                cleaned["likelihood"],
                cleaned["impact"],
                cleaned["existing_controls"],
                cleaned["recommended_controls"],
                cleaned["nist_function"],
                cleaned["treatment"],
                cleaned["owner"],
                cleaned["status"],
                cleaned["review_date"],
                cleaned["residual_likelihood"],
                cleaned["residual_impact"],
                risk_id,
            ),
        )
        if cursor.rowcount == 0:
            raise LookupError(f"Risk with ID {risk_id} was not found.")
    updated = get_risk_by_id(risk_id, db_path=db_path)
    assert updated is not None
    return updated


def delete_risk(risk_id: int, db_path: Path | str | None = None) -> bool:
    """Delete a risk by ID. Returns True if a row was removed."""
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM risks WHERE id = ?", (risk_id,))
        return cursor.rowcount > 0

