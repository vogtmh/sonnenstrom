"""Single-instance setup; everything else is configured on the Sonnenstrom settings page."""

import voluptuous as vol

from homeassistant import config_entries

DOMAIN = "sonnenstrom"


class SonnenstromFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 2

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="Sonnenstrom", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    def async_get_options_flow(config_entry):
        return SonnenstromOptions()


class SonnenstromOptions(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        return self.async_abort(reason="use_settings_page")
