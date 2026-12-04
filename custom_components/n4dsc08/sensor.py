from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from .entity import N4Entity

async def async_setup_entry(hass, entry, async_add_entities):
    _, coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Temperature(entry, coordinator, i) for i in range(8)])

class Temperature(CoordinatorEntity, N4Entity, SensorEntity):
    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "°C"
    _attr_suggested_display_precision = 1

    def __init__(self, entry, coordinator, channel):
        CoordinatorEntity.__init__(self, coordinator)
        N4Entity.__init__(self, entry)
        self._channel = channel
        self._attr_name = f"Temperatura {channel + 1}"
        self._attr_unique_id = f"{entry.entry_id}_temperature_{channel + 1}"

    @property
    def available(self):
        return super().available and self.coordinator.data is not None and self.coordinator.data[self._channel] != 0x8000

    @property
    def native_value(self):
        raw = self.coordinator.data[self._channel]
        if raw == 0x8000:
            return None
        signed = raw - 65536 if raw >= 32768 else raw
        return round(signed / 10, 1)
