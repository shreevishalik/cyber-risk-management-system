"""Unit tests for dashboard data helpers."""

from scoring import enrich_risks
from seed_data import INITIAL_RISKS
from ui.dashboard import build_matrix_data, get_top_risks


def test_build_matrix_data_covers_all_25_cells_and_counts_accurately():
    risks = enrich_risks(INITIAL_RISKS)

    inherent = build_matrix_data(risks, use_residual=False)
    assert len(inherent) == 25
    assert sum(len(items) for items in inherent.values()) == 18
    # RSK-002 and RSK-003 are both inherent L=4, I=5 (score 20)
    assert {r["risk_code"] for r in inherent[(4, 5)]} == {"RSK-002", "RSK-003"}

    residual = build_matrix_data(risks, use_residual=True)
    assert len(residual) == 25
    assert sum(len(items) for items in residual.values()) == 18
    assert {r["risk_code"] for r in residual[(2, 4)]} == {"RSK-001", "RSK-003"}


def test_get_top_risks_returns_highest_scores_first():
    risks = enrich_risks(INITIAL_RISKS)
    top5 = get_top_risks(risks, limit=5)

    assert len(top5) == 5
    scores = [r["score"] for r in top5]
    assert scores == sorted(scores, reverse=True)
    assert scores[:3] == [20, 20, 20]
    assert top5[0]["risk_code"] == "RSK-001"

