"""Pure risk scoring logic.

Keeping scoring separate from the database and UI guarantees a single source of
truth: scores and risk levels are always calculated in code, never typed in by hand.
"""

from __future__ import annotations

from typing import Any

from config import LEVEL_BG_COLORS, LEVEL_COLORS, LEVEL_ORDER

MIN_RATING = 1
MAX_RATING = 5


def validate_rating(value: Any, field_name: str = "rating") -> int:
    """Validate that a likelihood or impact rating is an integer from 1 to 5.

    Booleans are rejected explicitly because bool is a subclass of int in Python.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field_name} must be a whole number from {MIN_RATING} to {MAX_RATING}.")
    if value < MIN_RATING or value > MAX_RATING:
        raise ValueError(f"{field_name} must be between {MIN_RATING} and {MAX_RATING} (got {value}).")
    return value


def calculate_score(likelihood: int, impact: int) -> int:
    """Return likelihood × impact after validating both inputs (range 1–25)."""
    valid_likelihood = validate_rating(likelihood, "Likelihood")
    valid_impact = validate_rating(impact, "Impact")
    return valid_likelihood * valid_impact


def get_risk_level(score: int) -> str:
    """Classify a risk score into Low (1–4), Medium (5–12), or High (15–25).

    Note: multiplying two integers in 1..5 never produces 13 or 14, so every
    valid product maps cleanly into one of the three bands.
    """
    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError("Score must be a whole number.")
    if 1 <= score <= 4:
        return "Low"
    if 5 <= score <= 12:
        return "Medium"
    if 15 <= score <= 25:
        return "High"
    raise ValueError(
        f"Score {score} is invalid. Valid risk scores are 1–4 (Low), 5–12 (Medium), or 15–25 (High)."
    )


def get_level_color(level: str) -> str:
    """Return the primary hex colour for a risk level."""
    if level not in LEVEL_COLORS:
        raise ValueError(f"Unknown risk level: {level!r}.")
    return LEVEL_COLORS[level]


def get_level_bg_color(level: str) -> str:
    """Return the soft background hex colour for a risk level."""
    if level not in LEVEL_BG_COLORS:
        raise ValueError(f"Unknown risk level: {level!r}.")
    return LEVEL_BG_COLORS[level]


def enrich_risk(risk: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of a risk record with calculated inherent and residual metrics.

    Any pre-existing score or level keys on the input dict are overwritten so
    displayed or exported values can never go stale.
    """
    enriched = dict(risk)
    score = calculate_score(enriched["likelihood"], enriched["impact"])
    residual_score = calculate_score(
        enriched["residual_likelihood"],
        enriched["residual_impact"],
    )
    enriched["score"] = score
    enriched["level"] = get_risk_level(score)
    enriched["residual_score"] = residual_score
    enriched["residual_level"] = get_risk_level(residual_score)
    return enriched


def enrich_risks(risks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Enrich a list of risk records with calculated scores and levels."""
    return [enrich_risk(risk) for risk in risks]


def summarize_levels(risks: list[dict[str, Any]], use_residual: bool = False) -> dict[str, int]:
    """Count risks in each level band (High, Medium, Low)."""
    level_key = "residual_level" if use_residual else "level"
    counts = {level: 0 for level in LEVEL_ORDER}
    for risk in risks:
        level = risk.get(level_key)
        if level not in counts:
            calculated = enrich_risk(risk)
            level = calculated[level_key]
        counts[level] += 1
    return counts

