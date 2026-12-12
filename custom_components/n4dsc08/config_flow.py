"""UI setup and options."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from .const import DOMAIN, DEFAULT_PORT, DEFAULT_SLAVE, DEFAULT_SCAN

class N4DSC08Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            from .modbus import DeviceClient
            client = DeviceClient(user_input["host"], user_input["port"], user_input["slave"])
            try:
                result = await client.read(160, 1)
                if len(result) != 1:
                    raise ValueError("Brak rejestru")
            except Exception as err:
            import logging
            logging.getLogger(__name__).exception("N4DSC08: Blad podczas odczytu rejestru 160")
            errors["base"] = "cannot_connect"
            finally:
                client.close()
            if not errors:
                await self.async_set_unique_id(f'{user_input["host"].lower()}:{user_input["port"]}:{user_input["slave"]}')
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=f'N4DSC08 ({user_input["host"]} / {user_input["slave"]})', data=user_input)
        schema = vol.Schema({vol.Required("host", default=(user_input or {}).get("host", "192.168.1.100")): str,
                             vol.Required("port", default=(user_input or {}).get("port", DEFAULT_PORT)): vol.All(vol.Coerce(int), vol.Range(min=1,max=65535)),
                             vol.Required("slave", default=(user_input or {}).get("slave", DEFAULT_SLAVE)): selector.NumberSelector(selector.NumberSelectorConfig(min=1, max=247, step=1, mode=selector.NumberSelectorMode.BOX))})
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return N4DSC08Options()

class N4DSC08Options(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        schema = vol.Schema({vol.Required("scan_interval", default=self.config_entry.options.get("scan_interval", DEFAULT_SCAN)): vol.All(vol.Coerce(int), vol.Range(min=5,max=3600))})
        return self.async_show_form(step_id="init", data_schema=schema)
