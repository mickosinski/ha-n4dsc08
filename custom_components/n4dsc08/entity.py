from homeassistant.helpers.entity import DeviceInfo
from .const import DOMAIN

class N4Entity:
    def __init__(self, entry):
        self._entry = entry

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(identifiers={(DOMAIN, self._entry.entry_id)}, name=self._entry.title, manufacturer="eletechsup", model="N4DSC08")
