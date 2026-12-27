from datetime import timedelta
from time import monotonic
from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from .bridge import DOMAIN, Problem

SCAN_INTERVAL = timedelta(minutes=10)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Privacy(entry)], True)


class Privacy(SwitchEntity):
    _attr_has_entity_name = True
    _attr_name = "Privacy Mode"
    _attr_icon = "mdi:camera-lock"

    def __init__(self, entry):
        self.camera = entry.runtime_data
        self._attr_unique_id = entry.entry_id + "_privacy"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id)},
                                  "name": "Eufy E30", "manufacturer": "Eufy",
                                  "model": "Indoor Cam E30"}

    @property
    def available(self):
        return self.camera.value is not None

    @property
    def is_on(self):
        return self.camera.value

    @property
    def extra_state_attributes(self):
        return {"last_error": self.camera.error, "confirmed_at": self.camera.confirmed_at}

    async def async_update(self):
        if self.camera.lock.locked() or (self.camera.checked and monotonic() - self.camera.checked < 5):
            return
        try:
            await self.camera.perform()
        except Problem:
            pass

    async def _set(self, op):
        try:
            await self.camera.perform(op)
        except Problem as err:
            raise HomeAssistantError(f"Privacy Mode ({err}). Check the camera in the Eufy app.") from None
        finally:
            self.async_write_ha_state()

    async def async_turn_on(self, **kwargs):
        await self._set("on")

    async def async_turn_off(self, **kwargs):
        await self._set("off")
