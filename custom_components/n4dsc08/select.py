from homeassistant.components.select import SelectEntity
from homeassistant.helpers.entity import EntityCategory
from .const import DOMAIN
from .entity import N4Entity

async def async_setup_entry(hass, entry, async_add_entities):
    client, _ = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ProbeMode(entry, client)])

class ProbeMode(N4Entity, SelectEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["Tryb 0 (domyslny)", "Tryb 1 (dlugie przewody)"]

    def __init__(self, entry, client):
        super().__init__(entry)
        self.client = client
        self._attr_name = "Tryb sond"
        self._attr_unique_id = f"{entry.entry_id}_probe_mode"
        self._attr_current_option = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        try:
            value = (await self.client.read(243))[0]
            self._attr_current_option = self._attr_options[value] if value in (0,1) else None
        except Exception:
            self._attr_available = False
        self.async_write_ha_state()

    async def async_select_option(self, option):
        await self.client.write(243, self._attr_options.index(option))
        self._attr_current_option = option
        self._attr_available = True
        self.async_write_ha_state()
