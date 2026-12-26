"""Sonnenstrom integration entry lifecycle."""

from pathlib import Path

from homeassistant.components import panel_custom, websocket_api
from homeassistant.components.frontend import add_extra_js_url, async_remove_panel, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, Platform

from .controller import Controller
from .settings import PANEL_PATH, PANEL_URL, get_settings, save_settings

DOMAIN = "sonnenstrom"
CARD_URL = "/sonnenstrom/card.js"
PLATFORMS = (Platform.SENSOR, Platform.SELECT)


async def async_setup_entry(hass, entry):
    if DOMAIN not in hass.data:
        directory = Path(__file__).parent
        await hass.http.async_register_static_paths([
            StaticPathConfig(CARD_URL, str(directory / "card.js"), False),
            StaticPathConfig(PANEL_URL, str(directory / "settings.js"), False),
        ])
        websocket_api.async_register_command(hass, get_settings)
        websocket_api.async_register_command(hass, save_settings)
        hass.data[DOMAIN] = True
    controller = entry.runtime_data = Controller(hass, entry.options)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await panel_custom.async_register_panel(
        hass, PANEL_PATH, "sonnenstrom-settings", module_url=PANEL_URL, require_admin=True,
    )
    add_extra_js_url(hass, CARD_URL)
    controller.start()
    entry.async_on_unload(entry.add_update_listener(_reload))
    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, controller.shutdown))
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if not await entry.runtime_data.shutdown():
        return False
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    remove_extra_js_url(hass, CARD_URL)
    async_remove_panel(hass, PANEL_PATH)
    return True
