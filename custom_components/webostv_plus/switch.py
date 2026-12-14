"""Power switch for LG webOS TV Plus (Wake-on-LAN on, webOS power off)."""

from __future__ import annotations

from typing import Any, cast

from aiowebostv import WebOsTvState

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN, WEBOSTV_EXCEPTIONS
from .helpers import WebOsTvConfigEntry, async_wake_tv

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WebOsTvConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the power switch."""
    async_add_entities([LgWebOSPowerSwitch(entry)])


class LgWebOSPowerSwitch(SwitchEntity):
    """TV power as a simple on/off switch."""

    _attr_has_entity_name = True
    _attr_translation_key = "power"
    _attr_device_class = SwitchDeviceClass.SWITCH
    _attr_should_poll = False

    def __init__(self, entry: WebOsTvConfigEntry) -> None:
        """Initialize the switch."""
        self._entry = entry
        self._client = entry.runtime_data
        self._attr_unique_id = f"{entry.unique_id}_power"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, cast(str, entry.unique_id))},
        )

    @property
    def is_on(self) -> bool:
        """Return true if the TV screen is on."""
        return bool(self._client.is_connected() and self._client.tv_state.is_on)

    async def async_added_to_hass(self) -> None:
        """Subscribe to TV state updates."""
        await self._client.register_state_update_callback(self._async_state_update)

    async def async_will_remove_from_hass(self) -> None:
        """Unsubscribe."""
        self._client.unregister_state_update_callback(self._async_state_update)

    async def _async_state_update(self, _tv_state: WebOsTvState) -> None:
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Wake the TV with Wake-on-LAN."""
        if not await async_wake_tv(self.hass, self._entry):
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="no_mac"
            )

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the TV off."""
        if not self.is_on:
            return
        try:
            await self._client.power_off()
        except WEBOSTV_EXCEPTIONS as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="communication_error",
                translation_placeholders={
                    "name": str(self._entry.title),
                    "func": "power_off",
                    "error": str(error),
                },
            ) from error
