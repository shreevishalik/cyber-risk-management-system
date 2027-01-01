"""Unit tests for database.py and seed_data.py."""

import pytest

from config import NIST_CSF_FUNCTIONS, STATUS_OPTIONS, TREATMENT_OPTIONS
from database import (
    add_risk,
    count_risks,
    delete_risk,
    get_all_risks,
    get_risk_by_code,
    get_risk_by_id,
    seed_if_empty,
    update_risk,
    validate_risk_data,
)
from scoring import summarize_levels
from seed_data import INITIAL_RISKS


def _sample_risk(**overrides):
    data = {
        "title": "Unsecured Admin API Endpoint",
        "description": "An internal admin route lacks authentication.",
        "category": "Application Security",
        "asset_affected": "Admin API service",
        "threat": "External attacker calling admin actions",
        "vulnerability": "Missing token verification middleware",
        "likelihood": 4,
        "impact": 4,
        "existing_controls": "Network IP allow-list only.",
        "recommended_controls": "Require signed JWT auth and role checks.",
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "Lead Developer",
        "status": "Open",
        "review_date": "2027-05-15",
        "residual_likelihood": 1,
        "residual_impact": 4,
    }
    data.update(overrides)
    return data


def test_seed_is_idempotent_and_loads_18_risks(tmp_path):
    db_path = tmp_path / "test.db"

    first_insert = seed_if_empty(db_path)
    second_insert = seed_if_empty(db_path)

    assert first_insert == 18
    assert second_insert == 0
    assert count_risks(db_path) == 18


def test_seed_data_contains_required_scenarios_and_no_manual_scores(tmp_path):
    db_path = tmp_path / "test.db"
    seed_if_empty(db_path)
    risks = get_all_risks(db_path)

    for raw in INITIAL_RISKS:
        assert "score" not in raw
        assert "level" not in raw
        assert "residual_score" not in raw

    titles_lower = " | ".join(risk["title"].lower() for risk in risks)
    assert "weak passwords" in titles_lower
    assert "data leakage" in titles_lower
    assert "malware" in titles_lower
    assert "data loss" in titles_lower

    # Confirm spread of High, Medium, and Low risks
    counts = summarize_levels(risks)
    assert counts["High"] == 6
    assert counts["Medium"] == 8
    assert counts["Low"] == 4

    # Confirm all 6 NIST CSF 2.0 functions, all treatments, and all statuses are used
    assert {r["nist_function"] for r in risks} == set(NIST_CSF_FUNCTIONS)
    assert {r["treatment"] for r in risks} == set(TREATMENT_OPTIONS)
    assert {r["status"] for r in risks} == set(STATUS_OPTIONS)


def test_add_get_update_delete_lifecycle(tmp_path):
    db_path = tmp_path / "test.db"
    seed_if_empty(db_path)

    created = add_risk(_sample_risk(), db_path=db_path)
    assert created["risk_code"] == "RSK-019"
    assert created["score"] == 16
    assert created["level"] == "High"
    assert created["residual_score"] == 4
    assert created["residual_level"] == "Low"

    fetched = get_risk_by_id(created["id"], db_path=db_path)
    assert fetched is not None
    assert fetched["title"] == "Unsecured Admin API Endpoint"

    by_code = get_risk_by_code("rsk-019", db_path=db_path)
    assert by_code is not None
    assert by_code["id"] == created["id"]

    updated = update_risk(
        created["id"],
        _sample_risk(
            title="Hardened Admin API Endpoint",
            likelihood=2,
            impact=3,
            status="In Progress",
        ),
        db_path=db_path,
    )
    assert updated["title"] == "Hardened Admin API Endpoint"
    assert updated["score"] == 6
    assert updated["level"] == "Medium"
    assert updated["status"] == "In Progress"

    assert delete_risk(created["id"], db_path=db_path) is True
    assert delete_risk(created["id"], db_path=db_path) is False
    assert get_risk_by_id(created["id"], db_path=db_path) is None
    assert count_risks(db_path) == 18


def test_sql_injection_input_is_stored_safely(tmp_path):
    db_path = tmp_path / "test.db"
    seed_if_empty(db_path)

    payload = "Test'; DROP TABLE risks; --"
    created = add_risk(_sample_risk(title=payload, owner="Mallory' OR '1'='1"), db_path=db_path)

    assert created["title"] == payload
    assert count_risks(db_path) == 19


def test_validation_rejects_bad_inputs():
    with pytest.raises(ValueError, match="Title is required"):
        validate_risk_data(_sample_risk(title="   "))

    with pytest.raises(ValueError, match="Likelihood"):
        validate_risk_data(_sample_risk(likelihood=6))

    with pytest.raises(ValueError, match="NIST CSF 2.0"):
        validate_risk_data(_sample_risk(nist_function="InventedFunction"))

    with pytest.raises(ValueError, match="Treatment"):
        validate_risk_data(_sample_risk(treatment="Ignore"))

    with pytest.raises(ValueError, match="Status"):
        validate_risk_data(_sample_risk(status="Pending"))

    with pytest.raises(ValueError, match="Review date"):
        validate_risk_data(_sample_risk(review_date="15-05-2027"))


def test_update_nonexistent_risk_raises(tmp_path):
    db_path = tmp_path / "test.db"
    seed_if_empty(db_path)
    with pytest.raises(LookupError):
        update_risk(9999, _sample_risk(), db_path=db_path)

