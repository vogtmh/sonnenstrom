"""Dashboard data and regulation diagnostics."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import UnitOfPower
from homeassistant.helpers.entity import EntityCategory


async def async_setup_entry(hass, entry, async_add_entities):
    controller = entry.runtime_data
    status = SonnenstromStatus(entry)
    sensors = []
    if controller.grid:
        sensors.append(SonnenstromPower(status, "budget", "Sonnenstrom PV surplus"))
    if controller.options.get("pv"):
        sensors.append(SonnenstromPower(status, "pv", "Sonnenstrom PV production"))
    sensors.extend(
        SonnenstromPower(status, key, f"Sonnenstrom {item['name']} target")
        for key, item in controller.assets.items()
    )
    async_add_entities([status, *sensors])


class SonnenstromStatus(SensorEntity):
    _attr_name = "Sonnenstrom Status"
    _attr_should_poll = False
    _attr_icon = "mdi:solar-power"

    def __init__(self, entry):
        self.controller = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_status"
        self.power_sensors = set()

    async def async_added_to_hass(self):
        self.controller.write_state = self.publish

    def publish(self):
        self.async_write_ha_state()
        for sensor in self.power_sensors:
            sensor.async_write_ha_state()

    async def async_will_remove_from_hass(self):
        self.controller.write_state = lambda: None

    @property
    def native_value(self):
        return self.controller.report["status"]

    @property
    def extra_state_attributes(self):
        return self.controller.report


class SonnenstromPower(SensorEntity):
    _attr_should_poll = False
    _attr_device_class = SensorDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, status, key, name):
        self.status = status
        self.controller = status.controller
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{status.unique_id}_power_{key}"

    async def async_added_to_hass(self):
        self.status.power_sensors.add(self)

    async def async_will_remove_from_hass(self):
        self.status.power_sensors.discard(self)

    @property
    def native_value(self):
        if self.key == "budget":
            return self.controller.report.get("budget")
        if self.key == "pv":
            return (self.controller.report.get("pv") or {}).get("power")
        return self.controller.targets.get(self.key)

    @property
    def extra_state_attributes(self):
        if self.key == "pv":
            return {"last_known": bool((self.controller.report.get("pv") or {}).get("power_stale"))}
        if self.key in self.controller.assets:
            return {"measured_power_w": self.controller.measured.get(self.key)}
        return None
