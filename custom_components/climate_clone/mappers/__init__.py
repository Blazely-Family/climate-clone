"""Mappers: work out what the clone shows from the facts.

Every mapper has the same shape:
    map_x(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]
so_far holds what earlier mappers worked out (only map_action needs it).
The returned dict holds the CloneState fields that mapper owns, and only those.
When no fan is linked the clone passes the source climate straight through.
"""
