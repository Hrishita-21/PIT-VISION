"""A small, transparent fan scoring model for targeted merchandise offers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FanProfile:
    race_interest: int
    driver_affinity: int
    recent_engagement: int
    purchase_history: int


@dataclass
class PropensityResult:
    score: int
    threshold: int
    triggered: bool
    reasons: list[str]
    offer: dict[str, str]


OFFERS = {
    "VER": {"name": "Red Bull Racing 2024 Cap", "price": "€34.95", "tag": "Driver match"},
    "LEC": {"name": "Scuderia Ferrari Team Tee", "price": "€49.95", "tag": "Race-week drop"},
    "HAM": {"name": "Mercedes AMG Petronas Cap", "price": "€39.95", "tag": "Fan favourite"},
}


def score_fan(profile: FanProfile, driver: str = "VER") -> PropensityResult:
    """Weighted score: visible signals make the decision easy to explain."""
    score = round(
        0.30 * profile.race_interest
        + 0.25 * profile.driver_affinity
        + 0.25 * profile.recent_engagement
        + 0.20 * profile.purchase_history
    )
    reasons = []
    if profile.driver_affinity >= 80:
        reasons.append("strong driver affinity")
    if profile.recent_engagement >= 75:
        reasons.append("high recent engagement")
    if profile.purchase_history >= 60:
        reasons.append("previous merchandise interest")
    return PropensityResult(
        score=score,
        threshold=70,
        triggered=score > 70,
        reasons=reasons or ["casual browsing signal"],
        offer=OFFERS.get(driver, OFFERS["VER"]),
    )
