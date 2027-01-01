"""Unit tests for scoring.py."""

import pytest

from scoring import (
    calculate_score,
    enrich_risk,
    get_level_bg_color,
    get_level_color,
    get_risk_level,
    summarize_levels,
    validate_rating,
)


def test_all_valid_rating_pairs_map_cleanly():
    """Every likelihood × impact pair from 1..5 must return a valid level."""
    for likelihood in range(1, 6):
        for impact in range(1, 6):
            score = calculate_score(likelihood, impact)
            level = get_risk_level(score)
            assert score == likelihood * impact
            assert level in {"Low", "Medium", "High"}


@pytest.mark.parametrize(
    ("score", "expected_level"),
    [
        (1, "Low"),
        (2, "Low"),
        (4, "Low"),
        (5, "Medium"),
        (6, "Medium"),
        (12, "Medium"),
        (15, "High"),
        (16, "High"),
        (25, "High"),
    ],
)
def test_risk_level_boundaries(score, expected_level):
    """Exact boundary values for Low (1–4), Medium (5–12), High (15–25)."""
    assert get_risk_level(score) == expected_level


@pytest.mark.parametrize("invalid_score", [-5, 0, 13, 14, 26, 100, True, False, 4.5, "5"])
def test_invalid_risk_scores_raise(invalid_score):
    """Impossible scores (like 13, 14) and non-integers must raise ValueError."""
    with pytest.raises(ValueError):
        get_risk_level(invalid_score)


@pytest.mark.parametrize("invalid_rating", [0, 6, -1, True, False, 3.0, "3", None])
def test_invalid_ratings_raise(invalid_rating):
    """Ratings outside integer 1..5 must raise ValueError."""
    with pytest.raises(ValueError):
        validate_rating(invalid_rating, "Likelihood")


def test_enrich_risk_overwrites_manual_stale_scores():
    """enrich_risk must always calculate fresh scores and ignore hand-typed values."""
    raw = {
        "risk_code": "RSK-999",
        "likelihood": 4,
        "impact": 5,
        "residual_likelihood": 1,
        "residual_impact": 4,
        "score": 1,
        "level": "Low",
        "residual_score": 25,
        "residual_level": "High",
    }
    enriched = enrich_risk(raw)

    assert enriched["score"] == 20
    assert enriched["level"] == "High"
    assert enriched["residual_score"] == 4
    assert enriched["residual_level"] == "Low"
    # Original dict should not be mutated
    assert raw["score"] == 1


def test_level_colors_and_invalid_level():
    assert get_level_color("High").startswith("#")
    assert get_level_bg_color("Low").startswith("#")
    with pytest.raises(ValueError):
        get_level_color("Critical")
    with pytest.raises(ValueError):
        get_level_bg_color("Unknown")


def test_summarize_levels_inherent_and_residual():
    sample = [
        {"likelihood": 5, "impact": 4, "residual_likelihood": 2, "residual_impact": 4},
        {"likelihood": 3, "impact": 3, "residual_likelihood": 1, "residual_impact": 2},
        {"likelihood": 1, "impact": 2, "residual_likelihood": 1, "residual_impact": 1},
    ]
    assert summarize_levels(sample) == {"High": 1, "Medium": 1, "Low": 1}
    assert summarize_levels(sample, use_residual=True) == {"High": 0, "Medium": 1, "Low": 2}

