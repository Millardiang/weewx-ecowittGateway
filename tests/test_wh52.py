"""WH52 soil moisture, temperature and EC sensor (ch_ec in the live data). From 2.0.0 to 2.3.1 the
driver skipped ch_ec, so a WH52 gave no readings, not even its moisture (1.0.x read it)."""

import pytest
from conftest import FakeGateway, load_dump

WH52 = {'channel': '1', 'name': '', 'battery': '5', 'voltage': '1.60', 'humidity': '41%', 'temp': '11.2',
        'unit': 'C', 'ec': '160'}


@pytest.fixture
def wh52(station):
    """The fixture's gateway with a WH52 on channel 1 (ID 8CA3), as Remy's, and its WH51 on channel 2."""
    dump = load_dump('gw2000_ws90.json')
    dump['get_livedata_info']['ch_ec'] = [dict(WH52)]
    sensor = wh51_ch1(dump)
    sensor.update(id='8CA3', batt='5', rssi='-58', signal='4')
    gw = FakeGateway(dump)
    station['ip_address'] = gw.address
    yield gw
    gw.close()


def wh51_ch1(dump):
    return next(s for page in range(1, 6) for s in dump[f'get_sensors_info?page={page}'] if s['type'] == '14')


def packet(egw, station, **config):
    source = egw.GatewaySource('gateway', {**station, **config})
    return source.loop_packet(source.collector.get_current_data())


def test_a_wh52_gives_moisture_temperature_ec_and_battery(egw, station, wh52):
    p = packet(egw, station)
    assert p['soilMoist1'] == 41 and p['soilmTemp1'] == 11.2 and p['soilEC1'] == 160
    assert p['wh51_ch1_volt'] == 1.6 and p['wh51_ch1_sig'] == 4
    assert p['soilMoist2'] == 33                       # the WH51 is unchanged


def test_units(egw, station, wh52):
    import weewx.units
    p = packet(egw, station)
    assert weewx.units.getUnitGroup('soilEC1') == 'group_usiecm'
    assert weewx.units.getUnitGroup('soilmTemp1') == 'group_temperature'
    us = weewx.units.to_US({**p, 'usUnits': p['usUnits']})
    assert us['soilEC1'] == 160 and us['soilmTemp1'] == pytest.approx(52.16)
    assert weewx.units.default_unit_label_dict['micro_siemens_per_centimeter'] == ' µS/cm'


def test_the_ec_placeholder_is_no_value(egw, station, wh52):
    wh52.responses['get_livedata_info']['ch_ec'][0]['ec'] = '4095'
    p = packet(egw, station)
    assert p['soilEC1'] is None and p['soilMoist1'] == 41


def test_an_ec_with_its_unit(egw, station, wh52):
    wh52.responses['get_livedata_info']['ch_ec'][0]['ec'] = '160 uS/cm'
    assert packet(egw, station)['soilEC1'] == 160


def test_sensor_map_moves_all_of_a_wh52(egw, station, wh52):
    p = packet(egw, station, sensor_map={'8CA3': '3'})
    assert p['soilMoist3'] == 41 and p['soilmTemp3'] == 11.2 and p['soilEC3'] == 160
    assert 'soilMoist1' not in p and 'soilmTemp1' not in p


def test_remys_sensor_map(egw, station, wh52):
    """[[sensor_map]] 8CA3 = 1: the WH52 is already on channel 1."""
    p = packet(egw, station, sensor_map={'8CA3': '1'})
    assert p['soilMoist1'] == 41 and p['soilmTemp1'] == 11.2 and p['soilEC1'] == 160


def test_ignore_no_signal_ignores_a_wh52_with_no_signal(egw, station, wh52):
    sensor = wh51_ch1(wh52.responses)
    sensor['signal'] = '0'
    p = packet(egw, station, ignore_no_signal='true')
    assert p.get('soilMoist1') is None and p.get('soilmTemp1') is None and p.get('soilEC1') is None


def test_sd_card_columns(egw):
    mapper = egw.SdMapper(driver_debug=egw.DebugOptions())
    rec = mapper.map_data({'Time': '2026-12-20 10:00', 'SoilMoisture CH1(%)': '41', 'SoilTemp CH1(℃)': '11.2',
                           'SoilEC CH1(us/cm)': '160'})
    assert rec['ch_soil.1.humidity'] == 41 and rec['ch_ec.1.temp'] == 11.2 and rec['ch_ec.1.ec'] == 160


def test_weewx_fields_lists_them(egw, station, wh52):
    source = egw.GatewaySource('gateway', station)
    fmap = source.mapper.field_map
    assert fmap['soilmTemp1'] == 'ch_ec.1.temp' and fmap['soilEC16'] == 'ch_ec.16.ec'
