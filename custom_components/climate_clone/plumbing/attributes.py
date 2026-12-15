"""Plumbing for attributes Home Assistant can change through a service, by domain.

Inputs: none. Output: ATTRIBUTES, a dict of (domain, attribute) -> Plumbing.
To support another changeable attribute, add one line here.
"""

from __future__ import annotations

from homeassistant.core import State

from ..shared.calls import call
from .base import NUMBER, SELECT, SWITCH, Plumbing


def _attr(name: str):
    return lambda state: state.attributes.get(name)


def _list(name: str):
    return lambda state: [str(v) for v in state.attributes.get(name) or []]


def _pct_limits(state: State) -> tuple[float, float, float]:
    return (0, 100, float(state.attributes.get("percentage_step") or 1))


def _select(domain: str, attr: str, options_attr: str, service: str) -> Plumbing:
    return Plumbing(
        SELECT,
        read=_attr(attr),
        options=_list(options_attr),
        write=lambda eid, v: call(domain, service, eid, **{attr: v}),
    )


ATTRIBUTES: dict[tuple[str, str], Plumbing] = {
    # Fans
    ("fan", "oscillating"): Plumbing(
        SWITCH, read=_attr("oscillating"), write=lambda eid, v: call("fan", "oscillate", eid, oscillating=bool(v))
    ),
    ("fan", "direction"): Plumbing(
        SELECT,
        read=_attr("direction"),
        options=lambda state: ["forward", "reverse"],
        write=lambda eid, v: call("fan", "set_direction", eid, direction=v),
    ),
    ("fan", "preset_mode"): _select("fan", "preset_mode", "preset_modes", "set_preset_mode"),
    ("fan", "percentage"): Plumbing(
        NUMBER,
        read=_attr("percentage"),
        limits=_pct_limits,
        write=lambda eid, v: call("fan", "set_percentage", eid, percentage=round(v)),
    ),
    # Climate devices
    ("climate", "swing_mode"): _select("climate", "swing_mode", "swing_modes", "set_swing_mode"),
    ("climate", "swing_horizontal_mode"): _select(
        "climate", "swing_horizontal_mode", "swing_horizontal_modes", "set_swing_horizontal_mode"
    ),
    ("climate", "fan_mode"): _select("climate", "fan_mode", "fan_modes", "set_fan_mode"),
    ("climate", "preset_mode"): _select("climate", "preset_mode", "preset_modes", "set_preset_mode"),
    # Covers (louvres, blinds)
    ("cover", "current_tilt_position"): Plumbing(
        NUMBER,
        read=_attr("current_tilt_position"),
        limits=lambda state: (0, 100, 1),
        write=lambda eid, v: call("cover", "set_cover_tilt_position", eid, tilt_position=round(v)),
    ),
    ("cover", "current_position"): Plumbing(
        NUMBER,
        read=_attr("current_position"),
        limits=lambda state: (0, 100, 1),
        write=lambda eid, v: call("cover", "set_cover_position", eid, position=round(v)),
    ),
}
