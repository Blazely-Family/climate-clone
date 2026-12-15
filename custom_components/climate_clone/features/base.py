"""The Feature shape every feature file fills in.

Inputs: none. Output: the Feature dataclass and the Shower / Writer signatures.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from ..models import Call, Command, Facts, Settings

# show(facts, settings, so_far) -> the fields this feature owns.
Shower = Callable[[Facts, Settings, dict[str, Any]], dict[str, Any]]
# write(command, facts, settings) -> service calls to make, in order.
Writer = Callable[[Command, Facts, Settings], list[Call]]

ON_CLIMATE = "climate"


@dataclass(frozen=True)
class Feature:
    """One capability of the source device, and how the clone carries it."""

    key: str  # stable id, also used in Configure's "leave out" list
    title: str  # shown in Configure
    detect: Callable[[Facts], bool]
    show: Shower
    writers: Mapping[str, Writer] = field(default_factory=dict)
    lives_on: str = ON_CLIMATE  # "climate", or the platform of its own entity ("switch", "number")
    always: bool = False  # can't be left out (the climate entity needs it)
