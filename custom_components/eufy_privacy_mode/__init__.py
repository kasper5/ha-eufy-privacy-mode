import shutil
from homeassistant.const import Platform
from .bridge import Camera

PLATFORMS = [Platform.SWITCH]


async def async_setup_entry(hass, entry):
    entry.runtime_data = Camera(hass, entry.data)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass, entry):
    await hass.async_add_executor_job(
        shutil.rmtree, hass.config.path(".storage", "eufy_privacy_mode_session"), True)
