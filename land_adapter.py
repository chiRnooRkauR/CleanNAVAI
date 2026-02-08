"""Adapter from abstract commands to land robot control payloads."""

from __future__ import annotations

from .abstract import CommandType, Command


def translate_land_command(command: Command) -> dict[str, float | str]:
    """Translate abstract commands for a differential-drive land robot."""

    if command.cmd == CommandType.MOVE:
        distance = float(command.params.get("distance", 0.0))
        return {"actuator": "wheels", "mode": "linear", "distance_m": distance}

    if command.cmd == CommandType.ROTATE:
        angle = float(command.params.get("angle", 0.0))
        return {"actuator": "wheels", "mode": "turn", "angle_deg": angle}

    if command.cmd == CommandType.PICK:
        return {"actuator": "arm", "mode": "pick"}

    if command.cmd == CommandType.DROP:
        return {"actuator": "arm", "mode": "drop"}

    if command.cmd == CommandType.STOP:
        return {"actuator": "wheels", "mode": "brake", "reason": command.params.get("reason", "")}

    return {"actuator": "none", "mode": "idle"}
