"""The clone's hub: one per config entry, shared by every entity on the clone device.

Inputs: the entry's Settings and state changes of the linked entities.
Outputs: the latest CloneState (and Facts) for the entities to show, a
notification to each entity when it changes, and run(command) which plans
and makes the service calls.

It holds no device logic itself: it only drives pipeline.py.
"""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event

from .models import CloneState, Command, Settings
from .pipeline import build_state, plan, read_facts


class CloneHub:
    """Keeps the CloneState fresh and runs commands for one clone."""

    def __init__(self, hass: HomeAssistant, entry_id: str, settings: Settings) -> None:
        self.hass = hass
        self.entry_id = entry_id
        self.settings = settings
        self.state: CloneState = build_state(read_facts(hass, settings), settings)
        self._listeners: list[Callable[[], None]] = []
        self._unsub: CALLBACK_TYPE | None = None

    @callback
    def start(self) -> None:
        """Begin listening to the linked entities."""
        self._unsub = async_track_state_change_event(self.hass, self.settings.linked_entities(), self._on_change)

    @callback
    def stop(self) -> None:
        """Stop listening."""
        if self._unsub:
            self._unsub()
            self._unsub = None

    @callback
    def add_listener(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        """Call listener after every refresh. Returns a function that removes it."""
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def _on_change(self, event: Event[EventStateChangedData]) -> None:
        self.refresh()

    @callback
    def refresh(self) -> None:
        """Re-run readers and mappers and tell every entity."""
        self.state = build_state(read_facts(self.hass, self.settings), self.settings)
        for listener in list(self._listeners):
            listener()

    async def run(self, command: Command) -> None:
        """Plan the calls for a command and make them in order."""
        facts = read_facts(self.hass, self.settings)
        for c in plan(command, facts, self.settings):
            await self.hass.services.async_call(c.domain, c.service, c.data, blocking=True)
