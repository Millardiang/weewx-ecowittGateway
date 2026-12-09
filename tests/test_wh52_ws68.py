"""WH52 soil moisture, temperature and EC sensors (the gateway's ch_ec array), and the WS68 wind and
solar sensor (the sensor list's wh68)."""

import weewx
import weewx.units

from conftest import FakeGateway, load_dump

# as a gateway gives them: a WH52 on soil channel 5, beside WH51s on channels 1 and 4
LIVE = {'ch_soil': [{'channel': '1', 'name': '', 'battery': '1', 'humidity': '45%'},
                    {'channel': '4', 'name': '', 'battery': '1', 'humidity': '51%'}],
        'ch_ec': [{'channel': '5', 'name': 'Veg bed', 'battery': '5', 'voltage': '', 'humidity': '26%',
                   'temp': '64.4', 'unit': 'F', 'ec': '290 uS/cm'}]}


def parse(egw, live, unit_system=weewx.METRICWX):
    return egw.EcowittHttpParser(unit_system=unit_system).parse_get_livedata_info(live)


def test_wh52_readings_on_its_soil_channel(egw):
    data = parse(egw, LIVE)
    assert data['ch_soil.5.humidity'] == 26
    assert round(data['ch_soil.5.temp'], 1) == 18.0            # 64.4 F
    assert data['ch_soil.5.ec'] == 290.0
    assert data['ch_soil.5.name'] == 'Veg bed' and data['ch_soil.5.voltage'] is None
    assert data['ch_soil.1.humidity'] == 45 and data['ch_soil.4.humidity'] == 51
    assert not any(key.startswith('ch_ec') for key in data)


def test_wh52_in_us_units(egw):
    data = parse(egw, LIVE, weewx.US)
    assert data['ch_soil.5.temp'] == 64.4 and data['ch_soil.5.ec'] == 290.0


def test_wh52s_without_wh51s(egw):
    data = parse(egw, {'ch_ec': [dict(LIVE['ch_ec'][0], channel='1', temp='18.0', unit='C')]})
    assert data['ch_soil.1.humidity'] == 26 and data['ch_soil.1.temp'] == 18.0


def test_a_channel_in_both_keeps_the_wh51_moisture(egw):
    data = parse(egw, {'ch_soil': [{'channel': '5', 'humidity': '40%'}], 'ch_ec': LIVE['ch_ec']})
    assert data['ch_soil.5.humidity'] == 40 and data['ch_soil.5.ec'] == 290.0


def test_wh52_readings_that_cannot_be_read(egw):
    data = parse(egw, {'ch_ec': [dict(LIVE['ch_ec'][0], humidity='--', temp='--.-', ec='-- uS/cm')]})
    assert data['ch_soil.5.humidity'] is None and data['ch_soil.5.temp'] is None
    assert data['ch_soil.5.ec'] is None


def test_conductivity_unit(egw):
    for system in (weewx.US, weewx.METRIC, weewx.METRICWX):
        assert weewx.units.std_groups[system]['group_conductivity'] == 'microsiemens_per_centimeter'
    assert weewx.units.default_unit_label_dict['microsiemens_per_centimeter'] == ' µS/cm'
    vt = weewx.units.ValueTuple(1.2, 'millisiemens_per_centimeter', 'group_conductivity')
    assert weewx.units.convert(vt, 'microsiemens_per_centimeter').value == 1200.0


def gateway_dump():
    dump = load_dump('gw2000_ws90.json')
    dump['get_livedata_info']['ch_ec'] = LIVE['ch_ec']
    return dump


def test_wh52_in_the_loop_packet(egw):
    """soilMoistN as a WH51 on that channel would have, soilTempN and soilECN."""
    http = FakeGateway(gateway_dump())
    source = egw.GatewaySource('gateway', {'ip_address': http.address, 'api': 'http', 'max_tries': '1',
                                           'retry_wait': '0', 'firmware_update_check_interval': '0',
                                           'catchup': {'source': 'none'}})
    try:
        packet = source.loop_packet(source.collector.get_current_data())
    finally:
        source.stop()
        http.close()
    assert packet['soilMoist5'] == 26 and round(packet['soilTemp5'], 1) == 18.0
    assert packet['soilEC5'] == 290.0
    assert packet['soilMoist2'] == 33                          # the fixture's WH51
    assert weewx.units.obs_group_dict['soilEC5'] == 'group_conductivity'
    assert weewx.units.obs_group_dict['soilTemp12'] == 'group_temperature'


def test_ws68_in_the_loop_packet(egw):
    """A WS68 (the sensor list's wh68) in place of the WS90: wind, light and UV from the live data,
    its battery and signal from the sensor list."""
    dump = load_dump('gw2000_ws90.json')
    for page in range(1, 6):
        for sensor in dump[f'get_sensors_info?page={page}']:
            if sensor['img'] == 'wh90':
                sensor.update(id='FFFFFFFE', batt='0', signal='0', rssi='--')
    dump['get_sensors_info?page=1'].append({'img': 'wh68', 'type': '1', 'name': 'Solar & Wind', 'id': '45A',
                                            'batt': '5', 'rssi': '-53', 'signal': '4', 'idst': '1'})
    http = FakeGateway(dump)
    source = egw.GatewaySource('gateway', {'ip_address': http.address, 'api': 'http', 'max_tries': '1',
                                           'retry_wait': '0', 'firmware_update_check_interval': '0',
                                           'catchup': {'source': 'none'}})
    try:
        packet = source.loop_packet(source.collector.get_current_data())
    finally:
        source.stop()
        http.close()
    assert packet['windSpeed'] == 3.2 and packet['windDir'] is not None and packet['windGust'] is not None
    assert packet['UV'] is not None and packet['radiation'] is not None
    assert packet['wh68_batt'] == 5 and packet['wh68_sig'] == 4 and packet['wh68_rssi'] == -53
    assert 'ws90_batt' not in packet
