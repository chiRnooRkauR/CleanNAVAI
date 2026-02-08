"""Structured state snapshot shared between perception and planning."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any, Iterable


@dataclass
class RobotPose:
    heading_deg: float = 0.0

    def to_dict(self) -> dict[str, float]:
        return {"heading_deg": self.heading_deg}


@dataclass
class DetectedObject:
    object_id: int
    label: str
    confidence: float
    bbox: tuple[int, int, int, int]
    distance_m: float
    angle_norm: float
    area_px: int
    priority: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.object_id,
            "type": self.label,
            "confidence": round(self.confidence, 4),
            "bbox": list(self.bbox),
            "distance": round(self.distance_m, 4),
            "angle": round(self.angle_norm, 4),
            "area": self.area_px,
            "priority": round(self.priority, 4),
        }


@dataclass
class WorldState:
    environment: str = "land"
    robot_pose: RobotPose = field(default_factory=RobotPose)
    trash_objects: list[DetectedObject] = field(default_factory=list)
    obstacles: list[DetectedObject] = field(default_factory=list)
    last_update_ts: float = field(default_factory=time)
    _next_object_id: int = 1

    def set_environment(self, environment: str) -> None:
        if environment in {"land", "water"}:
            self.environment = environment

    def _new_id(self) -> int:
        object_id = self._next_object_id
        self._next_object_id += 1
        return object_id

    def update_from_processed(self, objects: Iterable[dict[str, Any]]) -> None:
        trash: list[DetectedObject] = []
        obstacles: list[DetectedObject] = []

        for item in objects:
            detected = DetectedObject(
                object_id=self._new_id(),
                label=str(item["class"]),
                confidence=float(item["confidence"]),
                bbox=tuple(item["bbox"]),
                distance_m=float(item["distance"]),
                angle_norm=float(item["angle"]),
                area_px=int(item["area"]),
                priority=float(item.get("priority", 0.0)),
            )
            if detected.label == "obstacle":
                obstacles.append(detected)
            else:
                trash.append(detected)

        self.trash_objects = trash
        self.obstacles = obstacles
        self.last_update_ts = time()

    def reset(self) -> None:
        self.trash_objects.clear()
        self.obstacles.clear()
        self.last_update_ts = time()

    def to_dict(self) -> dict[str, Any]:
        return {
            "environment": self.environment,
            "robot_pose": self.robot_pose.to_dict(),
            "trash_objects": [obj.to_dict() for obj in self.trash_objects],
            "obstacles": [obj.to_dict() for obj in self.obstacles],
            "last_update_ts": self.last_update_ts,
        }
