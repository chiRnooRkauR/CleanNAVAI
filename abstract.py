"""Command abstraction shared by all robot adapters."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CommandType(str, Enum):
    """Canonical high-level commands used by the planner."""

    MOVE = "MOVE"
    ROTATE = "ROTATE"
    PICK = "PICK"
    DROP = "DROP"
    STOP = "STOP"
    IDLE = "IDLE"


@dataclass(frozen=True)
class Command:
    """Robot-agnostic command object."""

    cmd: CommandType
    params: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"cmd": self.cmd.value, **self.params}


def move(distance: float) -> Command:
    return Command(cmd=CommandType.MOVE, params={"distance": float(distance)})


def rotate(angle_deg: float) -> Command:
    return Command(cmd=CommandType.ROTATE, params={"angle": float(angle_deg)})


def pick() -> Command:
    return Command(cmd=CommandType.PICK)


def drop() -> Command:
    return Command(cmd=CommandType.DROP)


def stop(reason: str = "safety") -> Command:
    return Command(cmd=CommandType.STOP, params={"reason": reason})


def idle() -> Command:
    return Command(cmd=CommandType.IDLE)
