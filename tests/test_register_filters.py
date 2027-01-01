"""Unit tests for the risk register search and filter helper."""

from scoring import enrich_risks
from seed_data import INITIAL_RISKS
from ui.register import filter_risks


def _seeded_enriched():
    return enrich_risks(INITIAL_RISKS)


def test_filter_no_criteria_returns_all():
    risks = _seeded_enriched()
    assert len(filter_risks(risks)) == 18


def test_filter_by_search_query_case_insensitive():
    risks = _seeded_enriched()
    result = filter_risks(risks, search_query="RANSOMWARE")
    assert len(result) == 1
    assert result[0]["risk_code"] == "RSK-003"

    by_code = filter_risks(risks, search_query="rsk-001")
    assert len(by_code) == 1
    assert "Weak Passwords" in by_code[0]["title"]


def test_filter_by_level_and_nist_function():
    risks = _seeded_enriched()
    high_risks = filter_risks(risks, levels=["High"])
    assert len(high_risks) == 6
    assert all(r["level"] == "High" for r in high_risks)

    recover_high = filter_risks(risks, levels=["High"], nist_functions=["Recover"])
    assert len(recover_high) == 1
    assert recover_high[0]["risk_code"] == "RSK-006"


def test_filter_by_status_treatment_and_category():
    risks = _seeded_enriched()
    transfers = filter_risks(risks, treatments=["Transfer"])
    assert {r["risk_code"] for r in transfers} == {"RSK-008", "RSK-013"}

    closed_gov = filter_risks(
        risks,
        statuses=["Closed"],
        categories=["Governance & Compliance"],
    )
    assert len(closed_gov) == 1
    assert closed_gov[0]["risk_code"] == "RSK-017"


def test_filter_returns_empty_when_no_match():
    risks = _seeded_enriched()
    assert filter_risks(risks, search_query="nonexistent-xyz-999") == []

