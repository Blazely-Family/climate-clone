"""Plumbing: how a feature from your list is shown on the clone device, as-is.

Each item in the clone's feature list is "this entity" or "this attribute of
this entity", from any device. A Plumbing says how to show it and how to send
a change back, without renaming anything:

    kind     "switch", "select", "number" or "sensor" (read-only)
    read     state -> the value as the source has it
    options  state -> the choices, as the source lists them (select)
    limits   state -> (min, max, step) (number)
    write    (entity_id, value) -> the service call on the source

registry.find(domain, attribute) picks the Plumbing; anything it doesn't know
how to change is shown read-only.
"""
