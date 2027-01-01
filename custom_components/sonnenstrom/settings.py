"""Admin-only configuration API and option validation for the Sonnenstrom settings page."""

from datetime import time
from math import isfinite

import voluptuous as vol

from homeassistant.components import websocket_api as ws
from homeassistant.core import callback, valid_entity_id
from homeassistant.helpers import entity_registry as er

from .config_flow import DOMAIN
from .controller import DEFAULT_INTERVAL, DEFAULT_MAX, FIXED, MAX_BATTERY_POWER, MIN_POWER

PANEL_PATH = "sonnenstrom-settings"
PANEL_URL = "/sonnenstrom/settings.js"


def entity(*domains):
    def check(value):
        if not isinstance(value, str) or not valid_entity_id(value) or value.split(".")[0] not in domains:
            raise vol.Invalid(f"Expected an entity of domain {', '.join(domains)}")
        return value
    return check


def number(low, high):
    def check(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise vol.Invalid("Expected a finite number")
        return float(value)
    return vol.All(check, vol.Range(min=low, max=high))


def clock(value):
    try:
        return time.fromisoformat(value).isoformat()
    except (TypeError, ValueError) as err:
        raise vol.Invalid("Expected a time like 18:00") from err


name = vol.All(str, vol.Strip, vol.Length(min=1, max=60))
sensor = entity("sensor")


def source(prefix):
    return {
        vol.Optional(prefix): sensor, vol.Optional(f"{prefix}_in"): sensor, vol.Optional(f"{prefix}_out"): sensor,
        vol.Optional(f"{prefix}_positive_in", default=True): bool,
    }


BATTERY = {
    vol.Required("name"): name,
    vol.Required("soc"): sensor,
    vol.Required("power"): sensor,
    vol.Optional("power_positive_in", default=True): bool,
    vol.Required("capacity"): number(.01, 1000),
    vol.Required("minimum_soc"): number(0, 99),
    vol.Optional("remaining"): sensor,
}
GRID = vol.Schema({**source("primary"), **source("backup")})
VARTA = vol.Schema({**BATTERY, vol.Optional("last_fetch"): sensor})
PROFILE = vol.Schema({
    **BATTERY,
    vol.Required("setpoint"): entity("number", "input_number"),
    vol.Required("positive_charge"): bool,
    vol.Optional("switch"): entity("switch"),
    vol.Optional("max_charge", default=DEFAULT_MAX): number(MIN_POWER, MAX_BATTERY_POWER),
    vol.Optional("max_discharge", default=DEFAULT_MAX): number(MIN_POWER, MAX_BATTERY_POWER),
    vol.Optional("control_interval", default=DEFAULT_INTERVAL): number(10, 300),
    vol.Optional("night_enabled", default=True): bool,
    vol.Optional("daily"): sensor,
    vol.Optional("priority", default=1): vol.All(int, vol.Range(min=1)),
})
CHARGER = vol.Schema({
    vol.Required("name"): name,
    vol.Required("switch"): entity("switch"),
    vol.Required("power"): sensor,
    vol.Required("fixed_w"): number(MIN_POWER, 100000),
    vol.Optional("daily"): sensor,
    vol.Optional("priority", default=1): vol.All(int, vol.Range(min=1)),
})
PV = vol.Schema({
    vol.Required("name"): name,
    vol.Required("power"): sensor,
    vol.Required("kwp"): number(.001, 1000),
    vol.Optional("daily"): sensor,
})
NIGHT = vol.Schema({
    vol.Optional("enabled", default=True): bool,
    vol.Optional("solar", default=True): bool,
    vol.Optional("start", default="18:00:00"): clock,
    vol.Optional("end", default="06:00:00"): clock,
    vol.Optional("varta_limit", default=5): number(0, 99),
})
OPTIONS = vol.Schema({
    vol.Optional("grid"): GRID,
    vol.Optional("varta"): VARTA,
    vol.Optional("pv", default=list): [PV],
    vol.Optional("profiles", default=list): [PROFILE],
    vol.Optional("chargers", default=list): [CHARGER],
    vol.Optional("night", default=dict): NIGHT,
})


def check_source(grid, prefix, required):
    combined, incoming, outgoing = (grid.get(prefix + suffix) for suffix in ("", "_in", "_out"))
    if not (combined or incoming or outgoing) and not required:
        return
    if not ((combined and not (incoming or outgoing)) or (not combined and incoming and outgoing and incoming != outgoing)):
        raise vol.Invalid("Select one signed power sensor or two different import/export sensors", path=["grid", prefix])


def validate_options(data):
    options = OPTIONS(data)
    if "grid" in options:
        check_source(options["grid"], "primary", True)
        check_source(options["grid"], "backup", False)
    night = options["night"]
    if night["enabled"] and not night["solar"] and night["start"] == night["end"]:
        raise vol.Invalid("Start and end of the night window must differ", path=["night"])
    seen = {}
    for group in ("pv", "profiles", "chargers"):
        for index, item in enumerate(options[group]):
            for field in ("power", "daily", "soc", "setpoint", "switch"):
                if value := item.get(field):
                    if value in seen and seen[value] != (group, index):
                        raise vol.Invalid(f"{value} is used by more than one device", path=[group, index, field])
                    seen[value] = (group, index)
    names = [item["name"] for group in ("pv", "profiles", "chargers") for item in options[group]]
    if len(names) != len(set(names)):
        raise vol.Invalid("Device names must be unique")
    return options


@ws.websocket_command({vol.Required("type"): "sonnenstrom/settings/get"})
@ws.require_admin
@callback
def get_settings(hass, connection, msg):
    entries = hass.config_entries.async_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_found", "Sonnenstrom is not configured")
        return
    entry = entries[0]
    registry = er.async_get(hass)
    connection.send_result(msg["id"], {
        "options": dict(entry.options), "fixed": {**FIXED, "default_max": DEFAULT_MAX, "default_interval": DEFAULT_INTERVAL},
        "status_entity": registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_status"),
        "mode_entity": registry.async_get_entity_id("select", DOMAIN, f"{entry.entry_id}_mode"),
    })


@ws.websocket_command({vol.Required("type"): "sonnenstrom/settings/save",
                       vol.Required("options"): dict, vol.Required("original"): dict})
@ws.require_admin
@callback
def save_settings(hass, connection, msg):
    entries = hass.config_entries.async_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_found", "Sonnenstrom is not configured")
        return
    entry = entries[0]
    if entry.options != msg["original"]:
        connection.send_error(msg["id"], "conflict", "Configuration changed since this page was opened")
        return
    controller = getattr(entry, "runtime_data", None)
    if controller is None:
        connection.send_error(msg["id"], "not_loaded", "Sonnenstrom must be loaded before saving")
        return
    if controller.active or controller.stuck or controller.lock.locked():
        connection.send_error(msg["id"], "control_busy", "Switch the mode to Off or Simulation and wait for device commands to finish before saving")
        return
    try:
        options = validate_options(msg["options"])
    except vol.Invalid as err:
        connection.send_error(msg["id"], "invalid_format", str(err))
        return
    hass.config_entries.async_update_entry(entry, options=options)
    connection.send_result(msg["id"], {"options": options})
