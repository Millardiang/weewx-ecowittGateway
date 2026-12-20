"""Issue #31: WeeWX and the network came back after a power cut, the gap wasn't filled."""

import io
import time
import urllib.error

import pytest
from conftest import FakeGateway, load_dump

HEAD = 'Time,Indoor Temperature(℃),Outdoor Temperature(℃)\n'
ROWS = [f'2026-12-19 {m // 60:02d}:{m % 60:02d},21.0,5.0\n' for m in range(18 * 60, 19 * 60 + 40)]
LAST_GOOD = int(time.mktime((2026, 12, 19, 18, 15, 0, 0, 0, -1)))
SDMMC = {'info': {'Name': 'SDHC', 'Interval': '1'},
         'file_list': [{'name': '202612A.csv', 'type': 'file', 'size': '1'}]}


@pytest.fixture
def sd(station):
    dump = load_dump('gw2000_ws90.json')
    dump['get_sdmmc_info'] = SDMMC
    gw = FakeGateway(dump, files={'202612A.csv': HEAD + ''.join(ROWS)})
    station.update(ip_address=gw.address, catchup={'source': 'device', 'file_port': str(gw.port)})
    yield gw
    gw.close()


def unreachable(egw, monkeypatch, fail, match=''):
    """The first 'fail' requests (with match in the URL) find no network; returns the waits."""
    real, waits, left = egw.urllib.request.urlopen, [], [fail]

    def urlopen(req, *args, **kwargs):
        url = req if isinstance(req, str) else req.full_url
        if match in url and left[0] > 0:
            left[0] -= 1
            raise urllib.error.URLError(OSError(101, 'Network is unreachable'))
        return real(req, *args, **kwargs)
    monkeypatch.setattr(egw.urllib.request, 'urlopen', urlopen)
    monkeypatch.setattr(egw.EcowittHttpApi, 'wait_to_retry',
                        lambda self, attempt: attempt < self.max_tries - 1 and not waits.append(self.retry_wait))
    return waits


def test_the_whole_gap_is_filled(make_driver, station, sd):
    recs = list(make_driver(**station).genArchiveRecords(LAST_GOOD))
    assert len(recs) == 84 and recs[0]['dateTime'] == LAST_GOOD + 60


def test_no_network_is_retried_max_tries_times(egw, gateway, monkeypatch):
    waits = unreachable(egw, monkeypatch, 3)
    api = egw.EcowittHttpApi(gateway.address, max_tries=5, retry_wait=60)
    assert api.get_version()
    assert sum(waits) == pytest.approx(180)


def test_no_network_gives_up_after_max_tries(egw, gateway, monkeypatch):
    waits = unreachable(egw, monkeypatch, 99)
    api = egw.EcowittHttpApi(gateway.address, max_tries=3, retry_wait=2)
    with pytest.raises(egw.DeviceIOError):
        api.get_version()
    assert sum(waits) == pytest.approx(4)        # no wait after the last attempt


def test_catchup_uses_the_configured_retries(egw, make_driver, station, sd, monkeypatch):
    station.update(max_tries='5', retry_wait='60')
    driver = make_driver(**station)
    unreachable(egw, monkeypatch, 4, 'get_sdmmc_info')
    assert len(list(driver.genArchiveRecords(LAST_GOOD))) == 84


def test_a_history_file_cut_short_is_read_again(egw, make_driver, station, sd, monkeypatch):
    real, cut = egw.urllib.request.urlopen, []

    def urlopen(req, *args, **kwargs):
        response = real(req, *args, **kwargs)
        if isinstance(req, str) and req.endswith('.csv') and not cut:
            cut.append(1)                        # the connection closes before the end
            data = response.fp.read(len(HEAD.encode()) + 10 * len(ROWS[0]))
            response.fp.close()
            response.fp = io.BytesIO(data)
        return response
    monkeypatch.setattr(egw.urllib.request, 'urlopen', urlopen)
    assert len(list(make_driver(**station).genArchiveRecords(LAST_GOOD))) == 84
    assert cut


def test_losing_the_gateway_between_requests_does_not_end_weewx(egw, make_driver, station, sd, monkeypatch, info_log):
    driver = make_driver(**station)
    real, calls = egw.EcowittDevice.get_sdmmc_info_data, []

    def sdmmc(self):
        calls.append(1)
        if len(calls) > 1:
            raise egw.DeviceIOError('gone')
        return real(self)
    monkeypatch.setattr(egw.EcowittDevice, 'get_sdmmc_info_data', sdmmc)
    assert list(driver.genArchiveRecords(LAST_GOOD)) == []
    assert 'History access error' in info_log.text


def test_a_catchup_without_records_is_logged(make_driver, station, sd, info_log):
    assert list(make_driver(**station).genArchiveRecords(LAST_GOOD + 86400)) == []
    assert 'Catchup: no records from the SD card after' in info_log.text


def test_a_catchup_that_could_not_start_is_logged(egw, make_driver, station, sd, monkeypatch, info_log):
    station['catchup'] = {'source': 'either', 'file_port': str(sd.port)}

    def sdmmc(self):
        raise egw.DeviceIOError('timed out')
    monkeypatch.setattr(egw.EcowittDevice, 'get_sdmmc_info_data', sdmmc)
    assert list(make_driver(**station).genArchiveRecords(LAST_GOOD)) == []
    assert 'no catchup' in info_log.text and 'timed out' in info_log.text


def test_shutting_down_interrupts_the_retry_wait(egw, make_driver, station, sd):
    station.update(max_tries='5', retry_wait='60')
    driver = make_driver(**station)
    sd.close()                                   # connections are refused from now on
    driver.start_sources()
    time.sleep(1.5)
    started = time.time()
    thread = driver.collector.thread
    driver.closePort()
    assert time.time() - started < 5 and not thread.is_alive()
