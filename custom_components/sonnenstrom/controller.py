"""Read HA entities, calculate setpoints and optionally send commands."""

import asyncio
from collections import deque
from datetime import time, timedelta
import logging
from math import isfinite
from time import monotonic

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.sun import get_astral_event_date
from homeassistant.util import dt as dt_util

from .model import Load, allocate, clock_night, daylight_budget, night_targets, stepped, usable_energy

_LOGGER = logging.getLogger(__name__)

MODES = ("off", "simulation", "on")
# A device counts as online while any of its own sensors reported within this window.
DEVICE_AGE = 300
PRIMARY_AGE = 20
BACKUP_AGE = 35
MARGIN = 100
MIN_POWER = 100
STEP = 50
DEFAULT_MAX = 800
DEFAULT_INTERVAL = 60
# Hard limit for any battery, regardless of configuration.
MAX_BATTERY_POWER = 2500
BATTERY_DELAY = 60
CONSUMER_DELAY = 300
FIXED = {"margin": MARGIN, "min_power": MIN_POWER, "max_power": MAX_BATTERY_POWER, "step": STEP, "battery_delay": BATTERY_DELAY,
         "consumer_delay": CONSUMER_DELAY, "primary_age": PRIMARY_AGE, "backup_age": BACKUP_AGE,
         "device_age": DEVICE_AGE}
INVALID = ("unavailable", "unknown")
MARKER_DOMAINS = ("sensor", "binary_sensor")
SENSOR_FIELDS = ("soc", "power", "power_in", "power_out", "remaining", "daily")
POWER = {"W": 1, "kW": 1000}


class ControlUnavailable(HomeAssistantError):
    """A control entity is unavailable, so the device is skipped instead of failing."""


class Controller:
    def __init__(self, hass, options):
        self.hass, self.options = hass, options
        self.grid = options.get("grid", {})
        self.varta = options.get("varta", {})
        self.last_varta_soc = None
        self.last_varta_power = None
        self.assets = {
            item.get("setpoint", item.get("switch")): item
            for group in ("chargers", "profiles") for item in options.get(group, [])
        }
        self.lock = asyncio.Lock()
        self.mode = "off"
        self.issued = {}
        self.sent_at = {}
        self.pending_stop = set()
        self.unavailable = set()
        self.since = {}
        self.targets = {}
        self.measured = {}
        self.source = None
        self.primary_reports = 0
        self.last_primary_report = None
        self.sim_issued, self.sim_energy, self.sim_sent_at = {}, {}, {}
        self.sim_log = deque(maxlen=20)
        self.sim_time = monotonic()
        self.report = {"status": "starting", "mode": self.mode}
        self.write_state = lambda: None
        self.write_mode = lambda: None
        self.unsubscribe = None
        self.night_cache = (None, [])
        self._command_error = False

    @property
    def active(self):
        return self.mode == "on"

    @property
    def stuck(self):
        """Devices Sonnenstrom started but could not stop yet."""
        return {key for key in self.pending_stop if self.issued.get(key)}

    def start(self):
        self.unsubscribe = async_track_time_interval(self.hass, self.tick, timedelta(seconds=5))

    def value(self, entity, units):
        state = self.hass.states.get(entity) if entity else None
        if state is None:
            return None
        factor = units.get(state.attributes.get("unit_of_measurement"))
        if factor is None:
            return None
        try:
            value = float(state.state) * factor
        except ValueError:
            return None
        return value if isfinite(value) else None

    def power(self, entity):
        return self.value(entity, POWER)

    def markers(self, entities):
        """Configured sensors plus every sensor of the devices they belong to."""
        result = {entity for entity in entities if entity}
        registry = er.async_get(self.hass)
        for device in {entry.device_id for entity in list(result)
                       if (entry := registry.async_get(entity)) and entry.device_id}:
            result.update(entry.entity_id for entry in er.async_entries_for_device(registry, device)
                          if entry.domain in MARKER_DOMAINS)
        return result

    def last_seen(self, entities):
        return max((state.last_reported for entity in self.markers(entities)
                    if (state := self.hass.states.get(entity)) and state.state not in INVALID), default=None)

    def seen_within(self, seen, age):
        return seen is not None and (dt_util.utcnow() - seen).total_seconds() <= age

    def alive(self, item):
        return self.seen_within(self.last_seen([item.get(field) for field in SENSOR_FIELDS]), DEVICE_AGE)

    @staticmethod
    def limit(item, key):
        return int(min(item[key], MAX_BATTERY_POWER))

    def device_id(self, item):
        registry = er.async_get(self.hass)
        for field in (*SENSOR_FIELDS, "setpoint", "switch"):
            if item.get(field) and (entry := registry.async_get(item[field])) and entry.device_id:
                return entry.device_id
        return None

    def held(self, key, current, desired, sent_at):
        """A battery keeps its setpoint for its control interval; stopping or reversing is never delayed."""
        item = self.assets[key]
        if "setpoint" not in item or not desired or current * desired < 0:
            return False
        return monotonic() - sent_at.get(key, float("-inf")) < item.get("control_interval", DEFAULT_INTERVAL)

    def controllable(self, item):
        return all((state := self.hass.states.get(entity)) is not None and state.state not in INVALID
                   for entity in (item.get("setpoint"), item.get("switch")) if entity)

    def measurement(self, item, prefix):
        if item.get(prefix):
            raw = self.power(item[prefix])
            return raw if raw is None or item.get(prefix + "_positive_in", True) else -raw
        incoming, outgoing = (self.power(item.get(prefix + key)) for key in ("_in", "_out"))
        if incoming is None or outgoing is None or min(incoming, outgoing) < 0:
            return None
        return incoming - outgoing

    def grid_source(self, prefix, age):
        keys = (prefix,) if self.grid.get(prefix) else (f"{prefix}_in", f"{prefix}_out")
        seen = self.last_seen([self.grid.get(key) for key in keys])
        if not self.seen_within(seen, age):
            return None, None
        return self.measurement(self.grid, prefix), seen

    def net(self):
        primary, seen = self.grid_source("primary", PRIMARY_AGE)
        backup, _ = self.grid_source("backup", BACKUP_AGE)
        if primary is None:
            self.primary_reports = 0
            self.last_primary_report = None
        elif self.last_primary_report is None or seen > self.last_primary_report:
            self.last_primary_report = seen
            self.primary_reports += 1
        if primary is not None and (self.source != "backup" or backup is None or self.primary_reports >= 3):
            self.source = "primary"
            return -primary
        if backup is not None:
            self.source = "backup"
            return -backup
        self.source = None
        return None

    def soc(self, item):
        value = self.value(item.get("soc"), {"%": 1})
        return value if value is not None and 0 <= value <= 100 else None

    def varta_fetch_is_fresh(self, entity_id):
        state = self.hass.states.get(entity_id)
        try:
            stamp = dt_util.parse_datetime(state.state) if state else None
        except ValueError:
            return False
        return bool(stamp is not None and stamp.tzinfo is not None
                    and 0 <= (dt_util.utcnow() - stamp).total_seconds() <= DEVICE_AGE)

    def daily(self, item):
        return self.value(item.get("daily"), {"kWh": 1, "Wh": .001})

    def battery(self, item, soc, watts, discharge_floor):
        minimum, capacity = item["minimum_soc"], item["capacity"]
        usable = usable_energy(capacity, 100, minimum)
        available = None if soc is None else usable_energy(capacity, soc, minimum)
        minutes = None
        if soc is not None and watts is not None and abs(watts) >= 10:
            minutes = self.value(item.get("remaining"), {"h": 60, "min": 1, "s": 1 / 60})
            if minutes is None:
                kwh = capacity * (100 - soc) / 100 if watts > 0 else usable_energy(capacity, soc, discharge_floor)
                minutes = kwh * 60000 / abs(watts)
        return {"name": item["name"], "soc": soc if "setpoint" not in item or available is None else 100 * available / usable,
                "available": available, "capacity": usable, "power": watts, "minutes": minutes}

    def simulated_soc(self, key, item, soc):
        if soc is None or self.mode != "simulation":
            return soc
        return max(0, min(100, soc + self.sim_energy.get(key, 0) / (item["capacity"] * 10)))

    def night(self, now):
        options = self.options.get("night", {})
        if not options.get("enabled"):
            return None, False
        if not options["solar"]:
            return clock_night(now, time.fromisoformat(options["start"]), time.fromisoformat(options["end"])), False
        if self.night_cache[0] != now.date():
            windows = []
            for date in (now.date() - timedelta(days=1), now.date()):
                start = get_astral_event_date(self.hass, "sunset", date)
                end = get_astral_event_date(self.hass, "sunrise", date + timedelta(days=1))
                if start is not None and end is not None:
                    windows.append((dt_util.as_local(start), dt_util.as_local(end)))
            self.night_cache = now.date(), windows
        return next((start for start, end in self.night_cache[1] if start <= now < end), None), len(self.night_cache[1]) != 2

    def calculate(self):
        net = self.net()
        fetch = self.varta.get("last_fetch")
        varta_fresh = bool(self.varta) and (self.varta_fetch_is_fresh(fetch) if fetch else self.alive(self.varta))
        varta_power = self.measurement(self.varta, "power") if varta_fresh else None
        varta_soc = self.soc(self.varta) if varta_fresh else None
        powers, states, loads, batteries, profile_display = {}, {}, [], [], {}
        fixed_display, skipped = {}, {}
        if self.varta:
            display_soc = self.soc(self.varta)
            display_power = self.measurement(self.varta, "power")
            if display_soc is not None:
                self.last_varta_soc = display_soc
            if display_power is not None:
                self.last_varta_power = display_power
            battery = self.battery(self.varta, varta_soc, varta_power, self.varta["minimum_soc"])
            if varta_soc is None and self.last_varta_soc is not None:
                battery["soc"] = self.last_varta_soc
                battery["available"] = usable_energy(
                    self.varta["capacity"], self.last_varta_soc, self.varta["minimum_soc"]
                )
                battery["soc_stale"] = True
            if varta_power is None and self.last_varta_power is not None:
                battery["power"] = self.last_varta_power
                battery["power_stale"] = True
            battery.update(device_id=self.device_id(self.varta), entity=self.varta.get("soc"))
            batteries.append(battery)
        night, sun_missing = self.night(dt_util.now())
        for key, item in self.assets.items():
            profile = "setpoint" in item
            fresh = self.alive(item)
            if profile:
                raw_watts, raw_soc = self.measurement(item, "power"), self.soc(item)
                watts = raw_watts if fresh else None
                soc = states[key] = self.simulated_soc(key, item, raw_soc if fresh else None)
                battery = self.battery(item, raw_soc, raw_watts, item["minimum_soc"])
                if not fresh:
                    battery.update(minutes=None, soc_stale=raw_soc is not None, power_stale=raw_watts is not None)
                battery["daily"] = self.daily(item)
                batteries.append(battery)
                profile_display[key] = battery["soc"]
                minimum, maximum, step = MIN_POWER, self.limit(item, "max_charge"), STEP
                threshold, delay = MIN_POWER, BATTERY_DELAY
            else:
                switch = self.hass.states.get(item["switch"])
                raw = self.power(item.get("power"))
                raw = None if raw is None or raw < 0 else raw
                # A plug that reports itself as off draws nothing, even if its meter is silent.
                watts = 0 if switch is not None and switch.state == "off" else raw if fresh else None
                if watts is None and raw is not None:
                    fixed_display[key] = raw
                minimum = maximum = threshold = int(item["fixed_w"])
                step, delay = 1, CONSUMER_DELAY
            powers[key] = watts
            if key in self.unavailable or not self.controllable(item):
                skipped[key] = "control_unavailable"
            elif watts is None or (profile and soc is None):
                skipped[key] = "no_data"
            elif not profile or soc < 100:
                loads.append(Load(key, int(item["priority"]), minimum, maximum, step, threshold, delay))

        missing = [name for name, gone in (("grid", net is None), ("varta", varta_power is None),
                                           ("sun", sun_missing)) if gone]
        # Draw of a skipped device cannot be released, so it stays in the measured house load.
        known = [watts for key, watts in powers.items() if watts is not None and key not in skipped]
        status, budget, targets = "day", None, {}
        if missing:
            status = "missing"
        elif night:
            status = "night"
            policy = self.options["night"]
            keys = [key for key, item in self.assets.items() if item.get("night_enabled")]
            demand = max(0, -net - sum(known) - max(0, varta_power))
            charger_running = any(powers[key] is None or powers[key] >= 10
                                  for key, item in self.assets.items() if "setpoint" not in item)
            if varta_soc is not None and varta_soc <= policy["varta_limit"] and varta_power >= -10 and not charger_running:
                eligible = {key for key in keys if key not in skipped and states[key] > self.assets[key]["minimum_soc"]}
                for key, target in night_targets(keys, eligible, night, int(demand)).items():
                    targets[key] = -stepped(-target, MIN_POWER, self.limit(self.assets[key], "max_discharge"), STEP)
            else:
                status = "night_wait"
        else:
            budget = max(0, daylight_budget(net, varta_power, known) - MARGIN)
            for key in set(self.since) - {load.key for load in loads}:
                del self.since[key]
            targets = allocate(loads, budget, monotonic(), self.since, self.targets)
        if status != "day":
            self.since.clear()
        self.targets = {key: targets.get(key, 0) for key in self.assets}
        self.measured = powers
        for battery, key in zip(batteries[bool(self.varta):], [k for k, i in self.assets.items() if "setpoint" in i], strict=True):
            battery.update(target=self.targets[key], offline=key in skipped,
                           device_id=self.device_id(self.assets[key]), entity=self.assets[key].get("soc"))
        consumers = [{"name": item["name"], "power": fixed_display.get(key, powers[key]),
                      "power_stale": key in fixed_display, "target": self.targets[key],
                      "daily": self.daily(item), "soc": profile_display.get(key),
                      "battery": "setpoint" in item, "offline": key in skipped,
                      "device_id": self.device_id(item), "entity": item.get("power")} for key, item in self.assets.items()]
        pv_items = self.options.get("pv", [])
        pv = None
        if pv_items:
            generation = [self.power(item["power"]) for item in pv_items]
            daily = [self.daily(item) for item in pv_items]
            pv = {"power": None if any(value is None or value < 0 for value in generation) else sum(generation),
                  "power_stale": not all(self.alive(item) for item in pv_items),
                  "daily": None if None in daily else sum(daily), "max": sum(item["kwp"] * 1000 for item in pv_items)}
            if len(pv_items) == 1:
                pv.update(device_id=self.device_id(pv_items[0]), entity=pv_items[0]["power"])
        self.report = {"status": status, "mode": self.mode, "source": self.source, "budget": budget,
                       "active": self.active, "missing": missing,
                       "skipped": [{"name": self.assets[key]["name"], "reason": reason} for key, reason in skipped.items()],
                       "batteries": batteries, "consumers": consumers, "pv": pv,
                       "command_error": self._command_error}
        if self.mode == "simulation":
            self.report["simulation"] = list(self.sim_log)
        return powers

    async def command(self, key, watts):
        item = self.assets[key]
        switch = item.get("switch")
        number = item.get("setpoint")

        def require_available(entity_id):
            state = self.hass.states.get(entity_id)
            if state is None or state.state in INVALID:
                raise ControlUnavailable(f"Control entity unavailable: {entity_id}")

        async with asyncio.timeout(5):
            if number:
                if not -self.limit(item, "max_discharge") <= watts <= self.limit(item, "max_charge"):
                    raise HomeAssistantError(f"Setpoint outside configured limits: {key}")
                raw = watts if item["positive_charge"] else -watts
                if switch and not watts:
                    require_available(switch)
                    await self.hass.services.async_call("switch", "turn_off", {"entity_id": switch}, blocking=True)
                    return
                if switch:
                    require_available(switch)
                require_available(number)
                await self.hass.services.async_call(number.split(".")[0], "set_value",
                                                    {"entity_id": number, "value": raw}, blocking=True)
            if switch:
                require_available(switch)
                await self.hass.services.async_call("switch", "turn_on" if watts else "turn_off",
                                                    {"entity_id": switch}, blocking=True)

    async def send(self, key, watts):
        """Return "ok", "unavailable" (device skipped, retried later) or "failed"."""
        try:
            await self.command(key, watts)
        except ControlUnavailable as err:
            if key not in self.unavailable:
                _LOGGER.warning("%s; skipping %s until it is available again", err, self.assets[key]["name"])
            self.unavailable.add(key)
            self.pending_stop.add(key)
            return "unavailable"
        except (HomeAssistantError, ValueError, TimeoutError) as err:
            _LOGGER.error("Command to %s (%s W) failed: %s", key, watts, err)
            self._command_error = True
            if watts:
                # The command may have taken effect anyway; treat the device as possibly running.
                self.issued[key] = watts
            self.pending_stop.add(key)
            return "failed"
        self.issued[key] = watts
        if watts:
            self.sent_at[key] = monotonic()
        self.unavailable.discard(key)
        if not watts:
            self.pending_stop.discard(key)
        return "ok"

    async def stop(self):
        """Stop everything that may still run; return True if a command failed."""
        self.pending_stop.update(key for key, value in self.issued.items() if value)
        results = [await self.send(key, 0) for key in sorted(self.pending_stop)]
        return "failed" in results

    async def set_mode(self, mode):
        if mode not in MODES:
            raise HomeAssistantError(f"Unknown mode: {mode}")
        async with self.lock:
            if mode == self.mode:
                return
            if mode == "on":
                if not self.grid or not self.varta or not self.assets:
                    raise HomeAssistantError("Configure grid, Varta and at least one controllable device first")
                self.calculate()
                if self.report["status"] == "missing":
                    self.write_mode()
                    raise HomeAssistantError(f"Required measurements are missing or stale: {', '.join(self.report['missing'])}")
                self.pending_stop.update(self.assets)
            self.mode = "off"
            failed = await self.stop()
            if mode == "on" and failed:
                self.write_mode()
                raise HomeAssistantError("Could not establish a neutral starting state")
            if mode == "on":
                self._command_error = False
            else:
                self.forget_unstarted()
            self.targets.clear()
            self.since.clear()
            self.sim_issued.clear()
            self.sim_sent_at.clear()
            self.sim_energy.clear()
            self.sim_log.clear()
            self.sim_time = monotonic()
            self.mode = mode
            self.write_mode()
            self.report = {**self.report, "mode": mode, "active": self.active, "command_error": self._command_error}
            self.write_state()

    def forget_unstarted(self):
        # Outside "on", only keep retrying devices that Sonnenstrom itself started.
        self.pending_stop = self.stuck
        self.unavailable &= self.pending_stop

    async def set_active(self, active):
        await self.set_mode("on" if active else "off")

    async def regulate(self, powers):
        # Reduce first. Do not transfer the released capacity until it is visible in telemetry.
        reduced = failed = waiting = False
        for key, desired in self.targets.items():
            current = self.issued.get(key, 0)
            if key in self.pending_stop or current * desired < 0 or abs(desired) < abs(current):
                value = 0 if key in self.pending_stop or current * desired < 0 else desired
                if self.held(key, current, value, self.sent_at):
                    # Until this reduction is sent, the released power must not go to other devices.
                    waiting = True
                    continue
                result = await self.send(key, value)
                reduced |= result == "ok"
                failed |= result == "failed"
        if not reduced and not failed and not waiting and not self.pending_stop - self.unavailable and all(
            (watts is None and not self.issued.get(key)) or (watts is not None and (
                abs(watts) < 20 or (watts * self.issued.get(key, 0) > 0 and abs(watts) <= abs(self.issued[key]) + 50)))
            for key, watts in powers.items() if key not in self.unavailable
        ):
            for key, desired in self.targets.items():
                current = self.issued.get(key, 0)
                if desired != current and key not in self.unavailable and not self.held(key, current, desired, self.sent_at):
                    result = await self.send(key, desired)
                    if result != "ok":
                        failed |= result == "failed"
                        break
        if failed:
            self.mode = "off"
            await self.stop()
            self.forget_unstarted()
            self.write_mode()

    def simulate(self):
        now = dt_util.now().isoformat(timespec="seconds")
        for key, desired in self.targets.items():
            current = self.sim_issued.get(key, 0)
            if desired != current and not self.held(key, current, desired, self.sim_sent_at):
                if desired:
                    self.sim_sent_at[key] = monotonic()
                name = self.assets[key]["name"]
                _LOGGER.info("Simulation: would set %s to %s W", name, desired)
                self.sim_log.appendleft({"time": now, "device": name, "watts": desired})
                self.sim_issued[key] = desired
        self.report["simulation"] = list(self.sim_log)

    def integrate(self):
        now = monotonic()
        hours, self.sim_time = (now - self.sim_time) / 3600, now
        for key, watts in self.sim_issued.items():
            self.sim_energy[key] = self.sim_energy.get(key, 0) + watts * hours

    async def tick(self, _now=None):
        if self.lock.locked():
            return
        async with self.lock:
            if self.mode == "simulation":
                self.integrate()
            powers = self.calculate()
            if self.mode == "on":
                await self.regulate(powers)
            elif self.mode == "simulation":
                self.simulate()
            if self.mode != "on" and self.pending_stop:
                await self.stop()
            self.report.update(mode=self.mode, active=self.active, command_error=self._command_error)
            self.write_state()

    async def shutdown(self, _event=None):
        write_mode = self.write_mode
        if self.mode == "simulation":
            # Keep the select state so the simulation is restored after a reload or restart.
            self.write_mode = lambda: None
        try:
            await self.set_mode("off")
        finally:
            self.write_mode = write_mode
        if stuck := self.stuck:
            _LOGGER.error("Could not stop %s; stop the corresponding devices manually", sorted(stuck))
            if _event is None:
                self.write_mode()
                return False
        if self.unsubscribe:
            self.unsubscribe()
            self.unsubscribe = None
        return True
