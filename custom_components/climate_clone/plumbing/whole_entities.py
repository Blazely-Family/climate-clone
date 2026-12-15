"""Plumbing for a whole entity (no attribute picked), by domain.

Inputs: none. Output: WHOLE, a dict of domain -> Plumbing.
On/off things become a switch, lists a select, numbers a number.
Any other domain is shown read-only by registry.find.
"""

from __future__ import annotations

from homeassistant.core import State

from ..shared.calls import call
from .base import NUMBER, SELECT, SWITCH, Plumbing


def _on(state: State) -> bool:
    return state.state == "on"


def _on_off(domain: str) -> Plumbing:
    return Plumbing(SWITCH, read=_on, write=lambda eid, v: call(domain, "turn_on" if v else "turn_off", eid))


def _options(state: State) -> list[str]:
    return [str(o) for o in state.attributes.get("options") or []]


def _limits(state: State) -> tuple[float, float, float]:
    a = state.attributes
    return (float(a.get("min", 0)), float(a.get("max", 100)), float(a.get("step", 1)))


def _number_state(state: State) -> float | None:
    try:
        return float(state.state)
    except ValueError:
        return None


WHOLE: dict[str, Plumbing] = {
    "switch": _on_off("switch"),
    "input_boolean": _on_off("input_boolean"),
    "light": _on_off("light"),
    "fan": _on_off("fan"),
    "siren": _on_off("siren"),
    "select": Plumbing(
        SELECT,
        read=lambda s: s.state,
        options=_options,
        write=lambda eid, v: call("select", "select_option", eid, option=v),
    ),
    "input_select": Plumbing(
        SELECT,
        read=lambda s: s.state,
        options=_options,
        write=lambda eid, v: call("input_select", "select_option", eid, option=v),
    ),
    "number": Plumbing(
        NUMBER, read=_number_state, limits=_limits, write=lambda eid, v: call("number", "set_value", eid, value=v)
    ),
    "input_number": Plumbing(
        NUMBER, read=_number_state, limits=_limits, write=lambda eid, v: call("input_number", "set_value", eid, value=v)
    ),
}
