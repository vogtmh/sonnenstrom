"""Operating mode: off, simulation (dry run) or on (hardware control)."""

from homeassistant.components.select import SelectEntity
from homeassistant.helpers.restore_state import RestoreEntity

from .controller import MODES


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([SonnenstromMode(entry)])


class SonnenstromMode(SelectEntity, RestoreEntity):
    _attr_name = "Sonnenstrom Modus"
    _attr_should_poll = False
    _attr_icon = "mdi:solar-power-variant"
    _attr_options = list(MODES)
    _attr_translation_key = "mode"

    def __init__(self, entry):
        self.controller = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_mode"

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.controller.write_mode = self.async_write_ha_state
        # Only the simulation survives restarts; hardware control always needs a fresh opt-in.
        if (last := await self.async_get_last_state()) and last.state == "simulation":
            await self.controller.set_mode("simulation")

    async def async_will_remove_from_hass(self):
        self.controller.write_mode = lambda: None

    @property
    def current_option(self):
        return self.controller.mode

    async def async_select_option(self, option):
        await self.controller.set_mode(option)
