"""Convert image-space detections to motion-friendly spatial features."""

from __future__ import annotations

from typing import Sequence


def bbox_area(bbox: Sequence[int]) -> int:
    x1, y1, x2, y2 = bbox
    return max(0, x2 - x1) * max(0, y2 - y1)


def horizontal_offset(bbox: Sequence[int], image_width: int) -> float:
    """Normalized horizontal offset in [-1, 1]."""

    if image_width <= 0:
        return 0.0

    x1, _, x2, _ = bbox
    cx = (x1 + x2) / 2.0
    half_width = image_width / 2.0
    return (cx - half_width) / max(half_width, 1.0)


def estimate_distance(
    bbox: Sequence[int],
    image_height: int,
    reference_bbox_height_px: float = 180.0,
    reference_distance_m: float = 1.0,
) -> float:
    """Simple inverse-size distance estimate for first-stage prototyping."""

    if image_height <= 0:
        return 999.0

    _, y1, _, y2 = bbox
    bbox_height = max(float(y2 - y1), 1.0)
    distance = (reference_bbox_height_px / bbox_height) * reference_distance_m
    return float(max(0.05, min(distance, 50.0)))
