"""N4DSC08 integration."""
from datetime import timedelta
import logging
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .const import DOMAIN, DEFAULT_SCAN

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["sensor", "number", "select"]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    from .modbus import DeviceClient
    client = DeviceClient(entry.data["host"], entry.data["port"], entry.data["slave"])

    async def update():
        try:
            # FC03 0x00A0..0x00A7: eight signed temperatures in tenths of C.
            return await client.read(160, 8)
        except Exception as err:
            raise UpdateFailed(f"Modbus: {err}") from err

    coordinator = DataUpdateCoordinator(hass, _LOGGER, name=f"N4DSC08 {entry.entry_id}", update_method=update, update_interval=timedelta(seconds=entry.options.get("scan_interval", DEFAULT_SCAN)))
    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        client.close()
        raise
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = (client, coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        client, _ = hass.data[DOMAIN].pop(entry.entry_id)
        client.close()
        return True
    return False
