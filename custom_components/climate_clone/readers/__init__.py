"""Readers: turn one linked entity's state into plain facts.

Every reader has the same shape:
    read_x(state: State | None) -> XFacts
A missing or unavailable entity gives empty facts, never an error.
"""
