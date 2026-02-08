"""Adapter from abstract commands to water robot control payloads."""

from __future__ import annotations

from .abstract import CommandType, Command


def translate_water_command(command: Command) -> dict[str, float | str]:
    """Translate abstract commands for an autonomous surface vessel."""

    if command.cmd == CommandType.MOVE:
        distance = float(command.params.get("distance", 0.0))
        return {"actuator": "propeller", "mode": "thrust", "distance_m": distance}

    if command.cmd == CommandType.ROTATE:
        angle = float(command.params.get("angle", 0.0))
        return {"actuator": "rudder", "mode": "yaw", "angle_deg": angle}

    if command.cmd == CommandType.PICK:
        return {"actuator": "collector", "mode": "pick"}

    if command.cmd == CommandType.DROP:
        return {"actuator": "collector", "mode": "drop"}

    if command.cmd == CommandType.STOP:
        return {"actuator": "propeller", "mode": "idle", "reason": command.params.get("reason", "")}

    return {"actuator": "none", "mode": "idle"}
