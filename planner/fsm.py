"""Deterministic finite-state planner for cleanup behavior."""

from __future__ import annotations

from dataclasses import dataclass

from CleanNavAI.commands.abstract import Command, drop, idle, move, pick, rotate, stop
from CleanNavAI.reasoning.priority import rank_targets
from CleanNavAI.world_model.state import DetectedObject, WorldState


@dataclass
class FSMConfig:
    align_threshold: float = 0.05
    pick_distance_m: float = 0.35
    max_move_step_m: float = 1.25
    max_rotate_deg: float = 25.0
    scan_rotate_deg: float = 10.0
    obstacle_stop_distance_m: float = 0.5
    max_pick_attempts: int = 3


class CleanupFSM:
    """Finite-state machine that emits high-level abstract commands."""

    def __init__(self, config: FSMConfig | None = None) -> None:
        self.config = config or FSMConfig()
        self.state = "SEARCH"
        self.target_id: int | None = None
        self.frames_without_detection = 0
        self.pick_attempts = 0

    def reset(self) -> None:
        self.state = "SEARCH"
        self.target_id = None
        self.frames_without_detection = 0
        self.pick_attempts = 0

    def _nearest_obstacle(self, world: WorldState) -> DetectedObject | None:
        if not world.obstacles:
            return None
        return min(world.obstacles, key=lambda obj: obj.distance_m)

    def _get_target(self, world: WorldState) -> DetectedObject | None:
        if self.target_id is not None:
            for obj in world.trash_objects:
                if obj.object_id == self.target_id:
                    return obj
        ranked = rank_targets([obj.to_dict() for obj in world.trash_objects])
        if not ranked:
            return None
        chosen_id = int(ranked[0]["id"])
        self.target_id = chosen_id
        for obj in world.trash_objects:
            if obj.object_id == chosen_id:
                return obj
        return None

    def step(self, world: WorldState) -> list[Command]:
        obstacle = self._nearest_obstacle(world)
        if obstacle and obstacle.distance_m < self.config.obstacle_stop_distance_m:
            self.state = "AVOID"
            return [stop("obstacle"), rotate(30.0)]

        if not world.trash_objects:
            self.frames_without_detection += 1
            self.state = "SEARCH"
            self.target_id = None
            return [rotate(self.config.scan_rotate_deg)]

        self.frames_without_detection = 0

        if self.state in {"SEARCH", "SELECT_TARGET"}:
            self.state = "SELECT_TARGET"
            target = self._get_target(world)
            if target is None:
                return [idle()]
            self.state = "ALIGN"

        target = self._get_target(world)
        if target is None:
            self.state = "SEARCH"
            return [rotate(self.config.scan_rotate_deg)]

        if self.state == "ALIGN":
            if abs(target.angle_norm) <= self.config.align_threshold:
                self.state = "APPROACH"
            else:
                return [rotate(target.angle_norm * self.config.max_rotate_deg)]

        if self.state == "APPROACH":
            if target.distance_m <= self.config.pick_distance_m:
                self.state = "PICK"
            else:
                distance = min(
                    max(target.distance_m - self.config.pick_distance_m, 0.05),
                    self.config.max_move_step_m,
                )
                return [move(distance)]

        if self.state == "PICK":
            self.pick_attempts += 1
            if self.pick_attempts > self.config.max_pick_attempts:
                self.state = "SEARCH"
                self.pick_attempts = 0
                self.target_id = None
                return [stop("pick_failed")]
            self.state = "DISPOSE"
            return [pick()]

        if self.state == "DISPOSE":
            self.state = "SEARCH"
            self.target_id = None
            self.pick_attempts = 0
            return [drop()]

        return [idle()]

    def snapshot(self) -> dict[str, int | str | None]:
        return {
            "state": self.state,
            "target_id": self.target_id,
            "frames_without_detection": self.frames_without_detection,
            "pick_attempts": self.pick_attempts,
        }
