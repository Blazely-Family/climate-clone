"""Writers: turn one command into the service calls that carry it out.

Every writer has the same shape:
    write_x(command: Command, facts: Facts, settings: Settings) -> list[Call]
Writers only plan calls; climate.py makes them, in order. That keeps every
writer a pure function you can test without Home Assistant running.
"""
