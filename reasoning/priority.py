"""Priority scoring for cleanup targets."""

from __future__ import annotations

TYPE_WEIGHTS: dict[str, float] = {
    "hazard": 3.0,
    "plastic": 2.0,
    "metal": 2.0,
    "glass": 1.8,
    "paper": 1.0,
    "organic": 1.0,
    "obstacle": 0.0,
}


def compute_priority(*, label: str, area: float, confidence: float, distance: float) -> float:
    """Higher area/confidence and lower distance means higher priority."""

    weight = TYPE_WEIGHTS.get(label, 1.0)
    if label == "obstacle":
        return 0.0
    return (float(area) * float(confidence) * weight) / max(float(distance), 0.1)


def rank_targets(targets: list[dict]) -> list[dict]:
    return sorted(targets, key=lambda item: float(item.get("priority", 0.0)), reverse=True)
