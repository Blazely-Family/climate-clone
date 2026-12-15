"""Picks the Plumbing for one item of the feature list.

Input: the source entity's domain and the attribute picked (or None for the
whole entity). Output: a Plumbing. Anything not in attributes.py or
whole_entities.py is shown read-only, as-is.
"""

from __future__ import annotations

from .attributes import ATTRIBUTES
from .base import SENSOR, Plumbing
from .whole_entities import WHOLE


def find(domain: str, attribute: str | None) -> Plumbing:
    """The Plumbing for this entity / attribute."""
    if attribute:
        return ATTRIBUTES.get((domain, attribute)) or Plumbing(SENSOR, read=lambda s: s.attributes.get(attribute))
    return WHOLE.get(domain) or Plumbing(SENSOR, read=lambda s: s.state)
