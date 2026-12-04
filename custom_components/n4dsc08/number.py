"""Eight signed offset registers, in 0.1 C steps; raw signed 16-bit."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.helpers.entity import EntityCategory
from .const import DOMAIN
from .entity import N4Entity

async def async_setup_entry(hass, entry, async_add_entities):
    client, coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Correction(entry, client, coordinator, i) for i in range(8)] + [Anomaly(entry, client, coordinator)])

class BaseSetting(N4Entity, NumberEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(self, entry, client, coordinator, address, suffix, label):
        super().__init__(entry)
        self.client, self.coordinator, self.address = client, coordinator, address
        self._attr_unique_id = f"{entry.entry_id}_{suffix}"
        self._attr_name = label
        self._attr_native_value = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        try:
            self._attr_native_value = self.decode((await self.client.read(self.address))[0])
        except Exception:
            self._attr_available = False
        self.async_write_ha_state()

    def decode(self, raw):
        return raw

    def encode(self, value):
        return int(value)

    async def async_set_native_value(self, value):
        await self.client.write(self.address, self.encode(value))
        self._attr_native_value = value
        self._attr_available = True
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()

class Correction(BaseSetting):
    _attr_native_min_value = -3276.7
    _attr_native_max_value = 3276.7
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = "°C"

    def __init__(self, entry, client, coordinator, i):
        super().__init__(entry, client, coordinator, 192 + i, f"correction_{i+1}", f"Korekcja {i+1}")

    def decode(self, raw):
        return round((raw - 65536 if raw >= 32768 else raw) / 10, 1)

    def encode(self, value):
        return round(value * 10) & 0xffff

class Anomaly(BaseSetting):
    _attr_native_min_value = 0
    _attr_native_max_value = 255
    _attr_native_step = 1

    def __init__(self, entry, client, coordinator):
        super().__init__(entry, client, coordinator, 244, "anomaly", "Prog anomalii (0.1°C / 100 ms)")
