"""Configuration flow for N4DSC08."""

import logging

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import DOMAIN, DEFAULT_PORT, DEFAULT_SCAN

_LOGGER = logging.getLogger(__name__)


class N4DSC08Flow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle configuration of N4DSC08."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial configuration step."""

        errors = {}

        if user_input is not None:
            from .modbus import DeviceClient

            client = None

            try:
                client = DeviceClient(
                    user_input["host"],
                    int(user_input["port"]),
                    int(user_input["slave"]),
                )

                result = await client.read(160, 1)

                if len(result) != 1:
                    raise ValueError(
                        "Invalid response from register 160"
                    )

            except Exception:
                _LOGGER.exception(
                    "N4DSC08: Error reading register 160"
                )

                errors["base"] = "cannot_connect"

            finally:
                if client is not None:
                    client.close()

            if not errors:
                await self.async_set_unique_id(
                    f'{user_input["host"].lower()}:'
                    f'{user_input["port"]}:'
                    f'{user_input["slave"]}'
                )

                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=(
                        f'N4DSC08 '
                        f'({user_input["host"]} / '
                        f'{user_input["slave"]})'
                    ),
                    data=user_input,
                )

        schema = vol.Schema(
            {
                vol.Required(
                    "host",
                    default=(user_input or {}).get(
                        "host", "192.168.1.100"
                    ),
                ): str,

                vol.Required(
                    "port",
                    default=(user_input or {}).get(
                        "port", DEFAULT_PORT
                    ),
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=1, max=65535),
                ),

                vol.Required(
                    "slave",
                    default=(user_input or {}).get(
                        "slave", 1
                    ),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=1,
                        max=247,
                        step=1,
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the options flow."""
        return N4DSC08Options()


class N4DSC08Options(config_entries.OptionsFlow):
    """Handle integration options."""

    async def async_step_init(self, user_input=None):
        """Manage options."""

        if user_input is not None:
            return self.async_create_entry(data=user_input)

        schema = vol.Schema(
            {
                vol.Required(
                    "scan_interval",
                    default=self.config_entry.options.get(
                        "scan_interval", DEFAULT_SCAN
                    ),
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=5, max=3600),
                ),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
        )
