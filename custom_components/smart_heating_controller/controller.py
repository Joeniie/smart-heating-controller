from __future__ import annotations

import asyncio
import logging
from datetime import time

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.util import dt as dt_util

from .const import (
    CONF_AC_CLIMATE,
    CONF_END_TIME,
    CONF_PELLET_CLIMATE,
    CONF_PELLET_STATUS_SENSOR,
    CONF_SOURCE_SENSOR,
    CONF_START_TIME,
    CONF_TARGET_TEMPERATURE,
    DEFAULT_TARGET_TEMPERATURE,
)
from .logic import is_within_window, normalize_source

_LOGGER = logging.getLogger(__name__)


class HeatingController:
    """Apply the recommended heat source during a configured daily window."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.data = {**entry.data, **entry.options}
        self._lock = asyncio.Lock()
        self._unsub_state = None
        self._unsub_time = None
        self._off_requested: set[str] = set()
        self._last_action: str | None = None

    @property
    def _source_sensor(self) -> str:
        return self.data[CONF_SOURCE_SENSOR]

    @property
    def _pellet(self) -> str:
        return self.data[CONF_PELLET_CLIMATE]

    @property
    def _aircon(self) -> str:
        return self.data[CONF_AC_CLIMATE]

    @property
    def _pellet_status(self) -> str | None:
        return self.data.get(CONF_PELLET_STATUS_SENSOR) or None

    def _state(self, entity_id: str) -> str | None:
        state = self.hass.states.get(entity_id)
        return state.state if state else None

    def _window_active(self) -> bool:
        # Home Assistant's dt_util.now() uses the configured local timezone.
        now = dt_util.now()
        return is_within_window(
            now,
            self.data.get(CONF_START_TIME, time(7).isoformat()),
            self.data.get(CONF_END_TIME, time(21).isoformat()),
        )

    async def async_start(self) -> None:
        entities = [self._source_sensor, self._pellet, self._aircon]
        if self._pellet_status:
            entities.append(self._pellet_status)
        self._unsub_state = async_track_state_change_event(
            self.hass, entities, self._state_changed
        )
        self._unsub_time = async_track_time_change(
            self.hass, self._time_changed, second=0
        )
        await self.async_reconcile()

    async def async_stop(self) -> None:
        if self._unsub_state:
            self._unsub_state()
            self._unsub_state = None
        if self._unsub_time:
            self._unsub_time()
            self._unsub_time = None

    @callback
    def _state_changed(self, event: Event) -> None:
        self.hass.async_create_task(self.async_reconcile())

    @callback
    def _time_changed(self, now) -> None:
        self.hass.async_create_task(self.async_reconcile())

    async def _turn_off(self, entity_id: str) -> None:
        current_state = self._state(entity_id)
        if current_state == "off":
            self._off_requested.discard(entity_id)
            return
        if current_state in {None, "unknown", "unavailable"}:
            _LOGGER.warning("Cannot safely request shutdown for unavailable entity %s", entity_id)
            return
        # Some stove integrations report a non-off HVAC state during their
        # shutdown/cleaning cycle. Do not send repeated stop commands every minute.
        if entity_id in self._off_requested:
            return
        self._off_requested.add(entity_id)
        try:
            await self.hass.services.async_call(
                "climate", "turn_off", {"entity_id": entity_id}, blocking=True
            )
        except Exception:
            self._off_requested.discard(entity_id)
            raise

    async def _set_heat(self, entity_id: str) -> None:
        await self.hass.services.async_call(
            "climate", "set_hvac_mode",
            {"entity_id": entity_id, "hvac_mode": "heat"}, blocking=True
        )
        await self.hass.services.async_call(
            "climate", "set_temperature",
            {
                "entity_id": entity_id,
                "temperature": float(self.data.get(CONF_TARGET_TEMPERATURE, DEFAULT_TARGET_TEMPERATURE)),
            },
            blocking=True,
        )

    def _pellet_is_confirmed_off(self) -> bool:
        if self._pellet_status:
            status = self._state(self._pellet_status)
            return bool(status and status.strip().casefold() == "off")
        return self._state(self._pellet) == "off"

    async def async_reconcile(self) -> None:
        async with self._lock:
            if not self._window_active():
                await self._turn_off(self._pellet)
                await self._turn_off(self._aircon)
                self._last_action = "off_schedule"
                return

            source_state = self._state(self._source_sensor)
            source = normalize_source(source_state)
            if source is None:
                _LOGGER.warning(
                    "Recommended source %r is unknown or unavailable; leaving current climate state unchanged",
                    source_state,
                )
                self._last_action = "unknown_source"
                return

            if source == "pellet":
                await self._turn_off(self._aircon)
                if self._state(self._aircon) != "off":
                    _LOGGER.info("Waiting for air conditioner to turn off before starting pellet stove")
                    self._last_action = "waiting_for_aircon_off"
                    return
                if self._state(self._pellet) not in {"heat", "auto", "heat_cool"}:
                    await self._set_heat(self._pellet)
                self._last_action = "pellet"
                return

            # Switching to air conditioning: request pellet shutdown and require
            # explicit OFF confirmation before starting the heat pump.
            await self._turn_off(self._pellet)
            if not self._pellet_is_confirmed_off():
                _LOGGER.info("Waiting for pellet stove OFF confirmation before starting air conditioner")
                self._last_action = "waiting_for_pellet_off"
                return
            if self._state(self._aircon) not in {"heat", "auto", "heat_cool"}:
                await self._set_heat(self._aircon)
            self._last_action = "air_conditioner"
