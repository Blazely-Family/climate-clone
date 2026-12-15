"""Finds the linked fan's own name for "auto", "sleep" or a named speed preset.

Fans name their presets differently (Matter says "sleep_wind", others "sleep"),
so code asks here instead of hard-coding a brand's names.

Inputs: the fan's preset list. Outputs: the fan's exact preset name, or None.
"""

from __future__ import annotations

from ..const import FAN_AUTO_PRESETS, FAN_SLEEP_PRESETS


def find_preset(preset_modes: tuple[str, ...], wanted: tuple[str, ...]) -> str | None:
    """The first preset whose lower-case name is in wanted, keeping the fan's own casing."""
    by_lower = {p.lower(): p for p in preset_modes}
    for name in wanted:
        if name in by_lower:
            return by_lower[name]
    return None


def auto_preset(preset_modes: tuple[str, ...]) -> str | None:
    """The fan's name for its auto preset."""
    return find_preset(preset_modes, FAN_AUTO_PRESETS)


def sleep_preset(preset_modes: tuple[str, ...]) -> str | None:
    """The fan's name for its sleep / night preset."""
    return find_preset(preset_modes, FAN_SLEEP_PRESETS)


def is_auto(preset_mode: str | None) -> bool:
    """True when the fan's current preset is auto."""
    return preset_mode is not None and preset_mode.lower() in FAN_AUTO_PRESETS


def is_sleep(preset_mode: str | None) -> bool:
    """True when the fan's current preset is sleep / night."""
    return preset_mode is not None and preset_mode.lower() in FAN_SLEEP_PRESETS
