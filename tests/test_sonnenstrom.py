import tempfile
import unittest
from datetime import datetime, time, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, UrlManager
from homeassistant.exceptions import Unauthorized
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from custom_components.sonnenstrom import CARD_URL, async_setup_entry, async_unload_entry
from custom_components.sonnenstrom.config_flow import SonnenstromOptions
from custom_components.sonnenstrom.settings import PANEL_PATH, save_settings, validate_options
from custom_components.sonnenstrom.controller import DEVICE_AGE, Controller
from custom_components.sonnenstrom.model import Load, allocate, clock_night, daylight_budget, night_targets


class OptionsTests(unittest.IsolatedAsyncioTestCase):
    async def test_options_flow_points_to_settings_page(self):
        result = await SonnenstromOptions().async_step_init()
        self.assertEqual((result['type'], result['reason']), ('abort', 'use_settings_page'))


BATTERY = {'name': 'Marstek', 'soc': 'sensor.battery_soc', 'power': 'sensor.battery', 'capacity': 5.15,
           'minimum_soc': 12, 'setpoint': 'number.profile', 'positive_charge': False}


class SettingsPanelTests(unittest.TestCase):
    def test_save_checks_admin_and_active_control_before_updating(self):
        controller = SimpleNamespace(active=True, stuck=set(), lock=MagicMock())
        controller.lock.locked.return_value = False
        entry = SimpleNamespace(options={}, runtime_data=controller)
        entries = MagicMock()
        entries.async_entries.return_value = [entry]
        hass = SimpleNamespace(config_entries=entries)
        connection = MagicMock(user=SimpleNamespace(is_admin=False))
        msg = {'id': 1, 'original': {}, 'options': {'profiles': [BATTERY]}}
        with self.assertRaises(Unauthorized):
            save_settings(hass, connection, msg)
        connection.user.is_admin = True
        save_settings(hass, connection, msg)
        self.assertEqual(connection.send_error.call_args.args[1], 'control_busy')
        entries.async_update_entry.assert_not_called()
        controller.active = False
        save_settings(hass, connection, msg)
        saved = entries.async_update_entry.call_args.kwargs['options']
        self.assertEqual({key: saved['profiles'][0][key] for key in ('max_charge', 'max_discharge', 'night_enabled', 'priority')},
                         {'max_charge': 800, 'max_discharge': 800, 'night_enabled': True, 'priority': 1})
        self.assertEqual(saved['night'], {'enabled': True, 'solar': True, 'start': '18:00:00', 'end': '06:00:00', 'varta_limit': 5})

    def test_rejects_incomplete_or_conflicting_devices(self):
        for options in [
            {'pv': [{'name': 'PV', 'power': 'sensor.pv', 'kwp': float('nan')}]},
            {'pv': [{'name': name, 'power': 'sensor.pv', 'kwp': 5} for name in ('A', 'B')]},
            {'profiles': [{key: value for key, value in BATTERY.items() if key != 'positive_charge'}]},
            {'profiles': [{**BATTERY, 'max_charge': 50}]},
            {'profiles': [{**BATTERY, 'max_discharge': 2501}]},
            {'profiles': [BATTERY], 'chargers': [{'name': 'Plug', 'switch': 'switch.plug', 'power': 'sensor.battery', 'fixed_w': 2300}]},
            {'grid': {'backup': 'sensor.backup'}},
            {'grid': {'primary': 'sensor.grid', 'backup_in': 'sensor.backup'}},
        ]:
            with self.subTest(options=options), self.assertRaises(vol.Invalid):
                validate_options(options)
        self.assertEqual(validate_options({'grid': {'primary_in': 'sensor.a', 'primary_out': 'sensor.b'}})['grid'],
                         {'primary_in': 'sensor.a', 'primary_out': 'sensor.b', 'primary_positive_in': True, 'backup_positive_in': True})


class FrontendTests(unittest.IsolatedAsyncioTestCase):
    async def test_card_is_registered_on_setup_and_removed_on_unload(self):
        urls = UrlManager(MagicMock(), ['/other/card.js'])
        hass = SimpleNamespace(
            data={DATA_EXTRA_MODULE_URL: urls},
            http=SimpleNamespace(async_register_static_paths=AsyncMock()),
            config_entries=SimpleNamespace(
                async_forward_entry_setups=AsyncMock(),
                async_unload_platforms=AsyncMock(return_value=True),
            ),
            bus=MagicMock(),
        )
        entry = MagicMock(options={})
        with patch('custom_components.sonnenstrom.Controller') as controller:
            controller.return_value.shutdown = AsyncMock(return_value=True)
            for _ in range(2):
                self.assertTrue(await async_setup_entry(hass, entry))
                self.assertEqual(urls.urls, {CARD_URL, '/other/card.js'})
                panel = hass.data['frontend_panels'][PANEL_PATH]
                self.assertTrue(panel.require_admin)
                self.assertIsNone(panel.sidebar_title)
                self.assertTrue(await async_unload_entry(hass, entry))
                self.assertEqual(urls.urls, {'/other/card.js'})
                self.assertNotIn(PANEL_PATH, hass.data['frontend_panels'])
        hass.http.async_register_static_paths.assert_awaited_once()


class AllocationTests(unittest.TestCase):
    def test_delayed_priority_uses_reclaimable_power(self):
        loads = [Load('ev', 1, 2300, 2300, 1, 2500, 600), Load('battery', 2, 100, 1000, 50, 100, 0)]
        since = {}
        initial = allocate(loads, daylight_budget(1700, 0, [1000]), 0, since, {})
        self.assertEqual(initial, {'ev': 0, 'battery': 1000})
        self.assertEqual(allocate(loads, 2700, 599, since, initial), initial)
        self.assertEqual(allocate(loads, 2700, 600, since, initial), {'ev': 2300, 'battery': 400})
        self.assertEqual(daylight_budget(0, -500, [1400, -100]), 800)

    def test_rotation_stays_stable_across_midnight(self):
        now = datetime(2026, 12, 22, 22)
        first = clock_night(now, time(18), time(6))
        self.assertEqual(first, clock_night(now + timedelta(hours=4), time(18), time(6)))
        targets = night_targets(['a', 'b'], {'a', 'b'}, first, 200)
        next_night = night_targets(['a', 'b'], {'a', 'b'}, first + timedelta(days=1), 200)
        self.assertNotEqual(targets, next_night)
        self.assertEqual(sum(targets.values()), -200)


class ControllerTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        config_dir = tempfile.TemporaryDirectory()
        self.addCleanup(config_dir.cleanup)
        self.hass = HomeAssistant(config_dir.name)
        self.hass.config_entries = config_entries.ConfigEntries(self.hass, {})
        await self.hass.config_entries.async_initialize()
        dr.async_setup(self.hass)
        await dr.async_load(self.hass, load_empty=True)
        await er.async_load(self.hass, load_empty=True)
        self.calls = []
        for delay in ('BATTERY_DELAY', 'CONSUMER_DELAY'):
            patcher = patch(f'custom_components.sonnenstrom.controller.{delay}', 0)
            patcher.start()
            self.addCleanup(patcher.stop)

        async def call(service):
            self.calls.append((service.service, dict(service.data)))

        self.hass.services.async_register('number', 'set_value', call)
        self.hass.services.async_register('switch', 'turn_on', call)
        self.hass.services.async_register('switch', 'turn_off', call)
        self.hass.states.async_set('number.profile', '0')
        self.options = {
            'grid': {'primary': 'sensor.grid', 'backup': 'sensor.backup'},
            'varta': {'name': 'Varta', 'power': 'sensor.varta', 'soc': 'sensor.varta_soc', 'minimum_soc': 5, 'capacity': 5.8},
            'profiles': [{**BATTERY, 'max_charge': 500, 'max_discharge': 800, 'night_enabled': True, 'priority': 1}],
        }
        for entity, value in [('grid', -450), ('backup', -450), ('varta', 0), ('battery', 0), ('battery_soc', 12), ('varta_soc', 5)]:
            self.report(entity, value, '%' if entity.endswith('soc') else 'W')
        self.controller = Controller(self.hass, self.options)

    def report(self, name, value, unit='W'):
        self.hass.states.async_set(f'sensor.{name}', str(value), {'unit_of_measurement': unit})

    def device(self, *names):
        entry = config_entries.ConfigEntry(
            version=1, minor_version=1, domain='test', title='Test', data={}, options={}, source='user',
            unique_id=None, discovery_keys={}, subentries_data=None)
        self.hass.config_entries._entries[entry.entry_id] = entry
        device = dr.async_get(self.hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={('test', names[0])})
        for name in names:
            # Registering an entity whose state already exists would pick a different entity_id.
            state = self.hass.states.get(f'sensor.{name}')
            self.hass.states.async_remove(f'sensor.{name}')
            er.async_get(self.hass).async_get_or_create('sensor', 'test', name, suggested_object_id=name, device_id=device.id)
            if state:
                self.hass.states.async_set(state.entity_id, state.state, state.attributes)

    async def test_stale_fixed_load_zero_is_display_only(self):
        self.options['chargers'] = [{
            'name': 'Carplug2', 'power': 'sensor.carplug', 'switch': 'switch.carplug',
            'fixed_w': 2300, 'priority': 2,
        }]
        controller = Controller(self.hass, self.options)
        self.hass.states.async_set('switch.carplug', 'on')
        self.report('carplug', 0)
        await controller.tick()
        self.assertEqual(controller.measured['switch.carplug'], 0)
        now = dt_util.utcnow() + timedelta(seconds=DEVICE_AGE + 100)
        for name in ('grid', 'varta', 'battery', 'battery_soc'):
            self.hass.states.get(f'sensor.{name}').last_reported = now
        with patch.object(dt_util, 'utcnow', return_value=now):
            await controller.tick()
            plug = controller.report['consumers'][0]
            self.assertEqual((plug['power'], plug['power_stale'], plug['offline']), (0, True, True))
            self.assertIsNone(controller.measured['switch.carplug'])
            self.assertEqual(controller.report['status'], 'day')
            self.assertEqual(controller.report['skipped'], [{'name': 'Carplug2', 'reason': 'no_data'}])
            self.assertEqual(controller.targets['number.profile'], 350)
            self.hass.states.async_set('switch.carplug', 'off')
            await controller.tick()
            self.assertEqual(controller.measured['switch.carplug'], 0)
            self.assertEqual(controller.report['skipped'], [])
            self.hass.states.async_set('switch.carplug', 'on')
            self.report('carplug', 'unavailable')
            await controller.tick()
            plug = controller.report['consumers'][0]
            self.assertEqual((plug['power'], plug['power_stale']), (None, False))

    async def test_idle_varta_and_pv_stay_visible_without_granting_control(self):
        self.options['pv'] = [{'power': 'sensor.pv', 'kwp': 5}]
        self.report('pv', 0)
        self.report('varta_soc', 0, '%')
        now = dt_util.utcnow() + timedelta(seconds=DEVICE_AGE + 100)
        with patch.object(dt_util, 'utcnow', return_value=now):
            await self.controller.tick()
        varta = self.controller.report['batteries'][0]
        self.assertEqual((varta['soc'], varta['power'], varta['available']), (0, 0, 0))
        self.assertTrue(varta['soc_stale'] and varta['power_stale'])
        self.assertEqual(self.controller.report['pv']['power'], 0)
        self.assertTrue(self.controller.report['pv']['power_stale'])
        self.assertEqual(self.controller.report['status'], 'missing')

    async def test_varta_fetch_timestamp_controls_freshness(self):
        self.controller.varta['last_fetch'] = 'sensor.varta_fetch'
        now = dt_util.utcnow() + timedelta(seconds=DEVICE_AGE + 100)
        for name in ('grid', 'battery', 'battery_soc'):
            state = self.hass.states.get(f'sensor.{name}')
            state.last_reported = now
        with patch.object(dt_util, 'utcnow', return_value=now):
            for stamp, expected in [(now, 350), (now - timedelta(seconds=DEVICE_AGE), 350),
                                    (now - timedelta(seconds=DEVICE_AGE + 1), 0),
                                    (now + timedelta(seconds=1), 0), ('unknown', 0)]:
                with self.subTest(stamp=stamp):
                    self.hass.states.async_set('sensor.varta_fetch', stamp.isoformat() if isinstance(stamp, datetime) else stamp)
                    await self.controller.tick()
                    self.assertEqual(self.controller.targets['number.profile'], expected)
                    self.assertEqual(self.controller.report['batteries'][0].get('power_stale', False), not expected)

    async def test_dry_run_opt_in_signed_control_and_fallback(self):
        await self.controller.tick()
        self.assertEqual(self.calls, [])
        self.assertEqual(self.controller.targets['number.profile'], 350)
        self.assertEqual(self.controller.report['batteries'][1]['soc'], 0)
        self.assertAlmostEqual(self.controller.report['batteries'][1]['capacity'], 4.532)

        await self.controller.set_active(True)
        await self.controller.tick()
        self.assertEqual([data['value'] for _, data in self.calls], [0, -350])
        self.report('grid', 'unavailable')
        await self.controller.tick()
        self.assertEqual(self.controller.report['source'], 'backup')
        self.report('varta', 'unavailable')
        await self.controller.tick()
        self.assertEqual(self.controller.report['status'], 'missing')
        self.assertEqual(self.calls[-1][1]['value'], 0)

    async def test_night_only_uses_energy_above_reserve_and_correct_direction(self):
        self.options['night'] = {'enabled': True, 'solar': False, 'start': '18:00', 'end': '06:00', 'varta_limit': 5}
        self.options['profiles'][0]['max_discharge'] = 200
        self.report('grid', 300)
        with patch.object(dt_util, 'now', return_value=datetime(2026, 12, 22, 22)):
            await self.controller.set_active(True)
            await self.controller.tick()
            self.assertEqual(len(self.calls), 1)
            self.report('battery_soc', 50, '%')
            await self.controller.tick()
            self.assertEqual(self.calls[-1][1]['value'], 200)
            self.report('battery', -200)
            self.report('grid', 100)
            self.report('battery_soc', 12, '%')
            await self.controller.tick()
        self.assertEqual(self.calls[-1][1]['value'], 0)

    async def test_failed_start_writes_neutral_and_requires_rearming(self):
        async def fail(service):
            self.calls.append((service.service, dict(service.data)))
            if service.data['value']:
                raise HomeAssistantError('Test service rejected setpoint')

        self.hass.services.async_register('number', 'set_value', fail)
        await self.controller.set_active(True)
        with self.assertLogs('custom_components.sonnenstrom.controller', 'ERROR'):
            await self.controller.tick()
        self.assertEqual([data['value'] for _, data in self.calls], [0, -350, 0])
        self.assertFalse(self.controller.active)
        self.assertTrue(self.controller.report['command_error'])

    async def test_unavailable_control_target_is_skipped_and_neutralized_on_return(self):
        self.hass.states.async_set('number.profile', 'unavailable')
        with self.assertLogs('custom_components.sonnenstrom.controller', 'WARNING'):
            await self.controller.set_mode('on')
        await self.controller.tick()
        self.assertTrue(self.controller.active)
        self.assertEqual(self.calls, [])
        self.assertEqual(self.controller.report['skipped'], [{'name': 'Marstek', 'reason': 'control_unavailable'}])
        self.assertEqual(self.controller.stuck, set())
        await self.controller.set_mode('off')
        self.hass.states.async_set('number.profile', '0')
        await self.controller.tick()
        self.assertEqual(self.calls, [])
        self.hass.states.async_set('number.profile', 'unavailable')
        with self.assertLogs('custom_components.sonnenstrom.controller', 'WARNING'):
            await self.controller.set_mode('on')
        self.hass.states.async_set('number.profile', '0')
        await self.controller.tick()
        await self.controller.tick()
        self.assertEqual([data['value'] for _, data in self.calls], [0, -350])

    async def test_any_device_sensor_keeps_an_idle_battery_online(self):
        self.device('battery', 'battery_soc', 'battery_voltage')
        self.report('battery_voltage', 3.18, 'V')
        now = dt_util.utcnow() + timedelta(seconds=DEVICE_AGE + 100)
        for name in ('grid', 'backup', 'varta', 'varta_soc', 'battery_voltage'):
            self.hass.states.get(f'sensor.{name}').last_reported = now
        with patch.object(dt_util, 'utcnow', return_value=now):
            await self.controller.set_mode('on')
            await self.controller.tick()
            self.assertEqual(self.controller.targets['number.profile'], 350)
            device = er.async_get(self.hass).async_get('sensor.battery_voltage').device_id
            self.assertEqual(self.controller.report['batteries'][1]['device_id'], device)
            self.hass.states.get('sensor.battery_voltage').last_reported -= timedelta(seconds=DEVICE_AGE + 1)
            await self.controller.tick()
        self.assertEqual(self.controller.targets['number.profile'], 0)
        self.assertEqual(self.controller.report['skipped'], [{'name': 'Marstek', 'reason': 'no_data'}])

    async def test_simulation_logs_without_commands_and_fills_battery_virtually(self):
        await self.controller.set_mode('simulation')
        await self.controller.tick()
        self.assertEqual(self.calls, [])
        self.assertEqual([(e['device'], e['watts']) for e in self.controller.report['simulation']], [('Marstek', 350)])
        self.report('battery_soc', 95, '%')
        self.controller.sim_time -= 3600
        await self.controller.tick()
        self.assertEqual(self.controller.targets['number.profile'], 0)
        self.assertEqual(self.controller.report['simulation'][0]['watts'], 0)
        self.assertEqual(self.calls, [])

    async def test_switched_profile_sets_power_before_enabling(self):
        self.options['profiles'][0]['switch'] = 'switch.profile'
        self.hass.states.async_set('switch.profile', 'off')
        await self.controller.set_active(True)
        await self.controller.tick()
        await self.controller.set_active(False)
        self.assertEqual(self.calls, [
            ('turn_off', {'entity_id': 'switch.profile'}),
            ('set_value', {'entity_id': 'number.profile', 'value': -350}),
            ('turn_on', {'entity_id': 'switch.profile'}),
            ('turn_off', {'entity_id': 'switch.profile'}),
        ])

    async def test_draw_of_uncontrollable_device_is_not_given_to_other_loads(self):
        self.options['chargers'] = [{'name': 'Plug', 'power': 'sensor.plug', 'switch': 'switch.plug',
                                     'fixed_w': 700, 'priority': 2}]
        self.hass.states.async_set('switch.plug', 'off')
        self.report('plug', 0)
        self.report('grid', 0)
        self.report('battery', 800)
        self.hass.states.async_set('number.profile', 'unavailable')
        controller = Controller(self.hass, self.options)
        with self.assertLogs('custom_components.sonnenstrom.controller', 'WARNING'):
            await controller.set_mode('on')
        await controller.tick()
        await controller.tick()
        self.assertEqual(controller.targets['switch.plug'], 0)
        self.assertEqual(self.calls, [('turn_off', {'entity_id': 'switch.plug'})])

    async def test_failed_start_and_stop_blocks_unload(self):
        async def fail(service):
            raise HomeAssistantError('Test service rejected value')

        await self.controller.set_mode('on')
        self.hass.services.async_register('number', 'set_value', fail)
        with self.assertLogs('custom_components.sonnenstrom.controller', 'ERROR'):
            await self.controller.tick()
            self.assertFalse(await self.controller.shutdown())
        self.assertEqual(self.controller.stuck, {'number.profile'})

    async def test_shutdown_keeps_simulation_state_for_restore(self):
        self.controller.write_mode = MagicMock()
        await self.controller.set_mode('simulation')
        self.controller.write_mode.reset_mock()
        self.assertTrue(await self.controller.shutdown())
        self.controller.write_mode.assert_not_called()
        self.assertEqual(self.controller.mode, 'off')

    async def test_battery_power_uses_fixed_minimum_step_and_user_maximum(self):
        for export, expected in [(90, 0), (150, 150), (230, 200), (2000, 500)]:
            with self.subTest(export=export):
                self.report('grid', -export - 100)
                await self.controller.tick()
                self.assertEqual(self.controller.targets['number.profile'], expected)
        self.options['night'] = {'enabled': True, 'solar': False, 'start': '18:00', 'end': '06:00', 'varta_limit': 5}
        self.report('battery_soc', 50, '%')
        self.report('grid', 80)
        with patch.object(dt_util, 'now', return_value=datetime(2026, 12, 22, 22)):
            await self.controller.tick()
            self.assertEqual(self.controller.targets['number.profile'], 0)
            self.report('grid', 2000)
            await self.controller.tick()
        self.assertEqual(self.controller.targets['number.profile'], -800)

    async def test_battery_power_never_exceeds_hard_limit(self):
        self.options['profiles'][0].update(max_charge=4000, max_discharge=4000)
        self.report('grid', -5000)
        await self.controller.tick()
        self.assertEqual(self.controller.targets['number.profile'], 2500)
        with self.assertRaisesRegex(HomeAssistantError, 'outside configured limits'):
            await self.controller.command('number.profile', 2600)

    async def test_battery_setpoint_changes_at_most_once_per_control_interval(self):
        self.options['profiles'][0]['control_interval'] = 60
        clock = [1000.0]
        with patch('custom_components.sonnenstrom.controller.monotonic', lambda: clock[0]):
            await self.controller.set_mode('on')
            await self.controller.tick()
            # Budget = export + current battery charge - 100 W margin; the battery charges at the negated setpoint.
            for seconds, grid, expected in [(10, -550, [0, -350]), (61, -550, [0, -350, -500]),
                                            (70, 200, [0, -350, -500]), (122, 200, [0, -350, -500, -200])]:
                clock[0] = 1000 + seconds
                self.report('grid', grid)
                self.report('battery', -self.calls[-1][1]['value'])
                await self.controller.tick()
                self.assertEqual([data['value'] for _, data in self.calls], expected, seconds)
            clock[0] = 1125
            self.report('grid', 'unavailable')
            self.report('backup', 'unavailable')
            await self.controller.tick()
        self.assertEqual(self.calls[-1][1]['value'], 0)
