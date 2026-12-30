# weewx-ecowittGateway

**Version:** 2.3.2 · WeeWX driver and service for Ecowitt gateways and consoles
(local HTTP API, or the TCP API for the GW1000)

weewx-ecowittGateway is built on Gary Roderick's Ecowitt local HTTP API driver (`ecowitt_http.py`
0.1.0a28, [weewx-contrib/weewx-ecowitt_local_http](https://github.com/weewx-contrib/weewx-ecowitt_local_http)
at commit `31bdfe5`). It adds a sensor map, a choice of rain gauge for WeeWX's `rain`, `ecwLoop.json`
and MQTT export, the GW1000 (TCP API), an interactive and unattended installer, logging options,
`--dump-api`, `[[limits]]`, `ignore_no_signal`, `gateway_online`, checked catchup and several
gateways. See [CHANGELOG.md](CHANGELOG.md), and [DEVELOPMENT.md](DEVELOPMENT.md) for the tests and
the layout of the code.

Compared with `ecowitt_http.py` the driver is called `EcowittGateway`, its section of `weewx.conf`
is `[EcowittGateway]` and its file is `bin/user/weewx-ecowittGateway.py`. In the rest of this README,
"the Ecowitt Gateway driver" means this driver.

**Note:** General support issues for weewx-ecowittGateway should be raised in the Google Groups [weewx-user forum](https://groups.google.com/g/weewx-user "Google Groups weewx-user forum"). The weewx-ecowittGateway [Issues Page](https://github.com/Millardiang/weewx-ecowittGateway/issues "weewx-ecowittGateway Issues") should only be used for specific bugs in the Ecowitt Gateway driver code. It is recommended that even if an Ecowitt Gateway driver bug is suspected, users first post to the Google Groups [weewx-user forum](https://groups.google.com/g/weewx-user "Google Groups weewx-user forum").

## Description

The Ecowitt Gateway driver is a WeeWX driver that supports devices compatible with the Ecowitt Local HTTP API, and the GW1000 through the Ecowitt TCP API.

The Ecowitt Gateway driver utilises the Ecowitt Local HTTP API thus using a pull methodology for obtaining data from the device rather than the push methodology. This has the advantage of giving the user more control over when the data is obtained from the device.

The Ecowitt Gateway driver can be operated as a traditional WeeWX driver where it is the source of loop data, or it can be operated as a WeeWX service where it is used to augment loop data produced by another driver.

## Pre-Requisites

The Ecowitt Gateway driver requires:

- WeeWX v5.0.0 or greater
- Python v3.6 or later

**Note:** Whilst the Ecowitt Gateway driver has been written to be compatible with Python v3.6 and later, the driver utilises a number of features introduced in WeeWX v5.0.0 and hence cannot be reliably run under WeeWX v4.x and Python v3. The driver extension installer will refuse to install the driver under WeeWX v4 or earlier. The driver may be installed manually under WeeWX v4.x and Python v3, and it may work; however, this configuration is not supported. The driver will not run under Python v2.

## Installation Instructions

[INSTALL.md](INSTALL.md) is the step-by-step guide for Debian/apt and pip installs: what the installer
asks, switching from `ecowitt_http.py`, upgrading, removing, and installing unattended from a script,
Vagrant or Ansible. The summary follows.

### Installation as a WeeWX driver

1.  If the Ecowitt Gateway driver is to be installed on a fresh WeeWX installation first [install WeeWX](http://weewx.com/docs/5.1/usersguide/installing/) and configure WeeWX to use the *simulator* driver.

2.  Install the latest version of the Ecowitt Gateway driver using the [*weectl* utility](http://weewx.com/docs/5.1/utilities/weectl-extension/#install-an-extension).

    **Note:** The exact command syntax to invoke *weectl* on your system will depend on the installer used to install WeeWX. Refer to [Installation methods](http://weewx.com/docs/5.1/usersguide/installing/#installation-methods) in the WeeWX [User's Guide](http://weewx.com/docs/5.1/usersguide/introduction/).

    For WeeWX package installs:

        weectl extension install weewx-ecowittGateway-2.3.2.zip

    For WeeWX *pip* installs the Python virtual environment must be activated before the extension is installed:

        source ~/weewx-venv/bin/activate
        weectl extension install weewx-ecowittGateway-2.3.2.zip

    For WeeWX installs from *git* the Python virtual environment must be activated before the extension is installed:

        source ~/weewx-venv/bin/activate
        python3 ~/weewx/src/weectl.py extension install weewx-ecowittGateway-2.3.2.zip

    The installer asks for the device IP address (and checks it), whether to use the device as the
    station driver or as a service, which rain gauge WeeWX `rain` comes from, and the optional
    features (see [Configuration](#configuration)). Press Enter to accept the value in [brackets].
    Without a terminal, or with `ECOWITT_*` environment variables, it runs unattended: see
    [Unattended install](#unattended-install).

3.  Test the Ecowitt Gateway driver by running the driver file directly using the *--test-driver* command line option.

    For WeeWX package installs use:

        PYTHONPATH=/usr/share/weewx python3 /etc/weewx/bin/user/weewx-ecowittGateway.py --test-driver --ip-address=device_ip_address

    where *device_ip_address* is the IP address of the gateway device being used.

    For WeeWX *pip* installs the Python virtual environment must be activated before the driver is invoked:

        source ~/weewx-venv/bin/activate
        python3 ~/weewx-data/bin/user/weewx-ecowittGateway.py --test-driver --ip-address=device_ip_address

    where *device_ip_address* is the IP address of the gateway device being used.

    For WeeWX installs from *git* the Python virtual environment must be activated before the driver is invoked using the path to the local WeeWX *git* clone:

        source ~/weewx-venv/bin/activate
        PYTHONPATH=~/weewx/src python3 ~/weewx-data/bin/user/weewx-ecowittGateway.py --test-driver --ip-address=device_ip_address

    where *device_ip_address* is the IP address of the gateway device being used.

    You should observe loop packets being emitted on a regular basis. Once finished press *ctrl-c* to exit.

    **Note:** You will only see loop packets and not archive records when running the driver directly. This is because you are seeing output not from WeeWX, but rather directly from the driver.

4.  If you chose *driver* when installing, this step is not needed. Otherwise select and configure
    the driver (this is also how to change the rain source later):

    For WeeWX package installs use:

        weectl station reconfigure --driver=user.weewx-ecowittGateway

    For WeeWX *pip* installs the Python virtual environment must be activated before *weectl* is used to select and configure the driver:

        source ~/weewx-venv/bin/activate
        weectl station reconfigure --driver=user.weewx-ecowittGateway

    For WeeWX installs from *git* the Python virtual environment must be activated before *weectl.py* is used to select and configure the driver:

        source ~/weewx-venv/bin/activate
        python3 ~/weewx/src/weectl.py station reconfigure --driver=user.weewx-ecowittGateway

5.  You may choose to [run WeeWX directly](http://weewx.com/docs/5.1/usersguide/running/#running-directly) to observe the loop packets and archive records being generated by WeeWX. If WeeWX is already running stop WeeWX before running the driver directly.

6.  Once satisfied that the Ecowitt Gateway driver is operating correctly you can restart the WeeWX daemon:

        sudo /etc/init.d/weewx restart

    or

        sudo service weewx restart

    or

        sudo systemctl restart weewx

7.  You may wish to refer to the [wiki for Gary Roderick's ecowitt_http.py](https://github.com/gjr80/weewx-ecowitt_local_http/wiki) (written for `ecowitt_http.py`: use the names above) for further guidance on customising the operation of the Ecowitt Gateway driver and integrating device data into WeeWX generated reports.

### Installation as a WeeWX service

1. [Install WeeWX](http://weewx.com/docs/5.1/usersguide/installing/) and configure it to use either the *simulator* driver or another driver of your choice.

2. Install the Ecowitt Gateway driver extension using the *weectl* utility as per *Installation as a WeeWX driver* step&nbsp;2 above.

3. If you chose *service* when installing, this step is not needed. Otherwise edit *weewx.conf* and under the *[Engine] [[Services]]* stanza add an entry *user.weewx-ecowittGateway.EcowittHttpService* to the *data_services* option. It should look something like:

       [Engine]

           [[Services]]
               ....
               data_services = user.weewx-ecowittGateway.EcowittHttpService

4. Test the Ecowitt local HTTP service by running the driver file directly using the *--test-service* command line option.

   For WeeWX package installs use:

        PYTHONPATH=/usr/share/weewx:/etc/weewx/bin python3 /etc/weewx/bin/user/weewx-ecowittGateway.py --test-service --ip-address=device_ip_address

   where *device_ip_address* is the IP address of the device being used.

   For WeeWX *pip* installs the Python virtual environment must be activated before the driver is invoked:

        source ~/weewx-venv/bin/activate
        PYTHONPATH=~/weewx-data/bin python3 ~/weewx-data/bin/user/weewx-ecowittGateway.py --test-service --ip-address=device_ip_address

   where *device_ip_address* is the IP address of the device being used.

   For WeeWX installs from *git* the Python virtual environment must be activated before the driver is invoked using the path to the local WeeWX *git* clone:

        source ~/weewx-venv/bin/activate
        PYTHONPATH=~/weewx/src:~/weewx-data/bin python3 ~/weewx-data/bin/user/weewx-ecowittGateway.py --test-service --ip-address=device_ip_address

   where *device_ip_address* is the IP address of the gateway device being used.

   You should observe loop packets being emitted on a regular basis.

   **Note:** When the Ecowitt Gateway driver is run directly with the *--test-service* command line option a series of simulated loop packets are emitted every 10 seconds to simulate a running WeeWX instance. The gateway device is polled and the gateway device data added to the loop packets when available. As the default gateway device poll interval is 20 seconds not all loop packets will be augmented with gateway device data.

   **Note:** You will only see loop packets and not archive records when running the service directly. This is because you are seeing the direct output of the simulated loop packets and the Ecowitt local HTTP service and not WeeWX.

   Once finished press *ctrl-c* to exit.

5.  You may choose to [run WeeWX directly](http://weewx.com/docs/5.1/usersguide/running/#running-directly) to observe the loop packets and archive records being generated by WeeWX. Note that depending on the frequency of the loop packets emitted by the in-use driver and the polling interval of the Ecowitt local HTTP service, not all loop packets may include device data; however, provided the device polling interval is less than the frequency of the loop packets emitted by the in-use driver each archive record should contain device data.

6.  Once satisfied that the Ecowitt local HTTP service is operating correctly you can restart the WeeWX daemon:

        sudo /etc/init.d/weewx restart

    or

        sudo service weewx restart

    or

        sudo systemctl restart weewx

7.  You may wish to refer to the [wiki for Gary Roderick's ecowitt_http.py](https://github.com/gjr80/weewx-ecowitt_local_http/wiki) (written for `ecowitt_http.py`: use the names above) for further guidance on customising the operation of the Ecowitt Gateway driver and integrating device data into WeeWX generated reports.


## Configuration

The settings are in the `[EcowittGateway]` section of `weewx.conf`. The installer writes them from
your answers; edit `weewx.conf` and restart WeeWX to change them later.

### Rain source

The driver reports each gauge's running totals (`t_rainyear` for a tipping gauge, `p_rainyear` for a
piezo gauge) and WeeWX works out the rain in each period from them (`[StdWXCalculate] [[Delta]]`).
WeeWX `rain` and `rainRate` come from the gauge you choose (`tipping`, `piezo` or `none`); the other
gauge, if paired, is recorded in `t_rain`/`t_rainrate` or `p_rain`/`p_rainrate`. To change it, run
`weectl station reconfigure --driver=user.weewx-ecowittGateway`.

If `[StdWXCalculate] [[Delta]] [[[rain]]]` names a total the driver doesn't produce (WeeWX's own
default, when there is no such rule, is `totalRain`), `rain` stays empty, and the driver logs a
warning when WeeWX starts.

**Keep the `[[Delta]]` rules.** The installer writes them:

    [StdWXCalculate]
        [[Delta]]
            [[[rain]]]
                input = t_rainyear       # or p_rainyear for a piezo gauge
            [[[p_rain]]]
                input = p_rainyear
            [[[lightning_strike_count]]]
                input = lightningcount

This driver doesn't send `rain` itself, so they don't count rain twice: `rain` comes only from the
`[[[rain]]]` rule. Without that rule `rain` is empty, and with it removed WeeWX looks for
`totalRain` instead. (A driver that sends its own `rain` needs no `[[[rain]]]` rule.)

### Sensor map

Multi-channel sensors (WN31, WN34, WN35, WH41, WH51/WH52, WH54, WH55) can be fixed to a channel by sensor
ID, so a sensor re-paired onto another channel (eg after a battery change) keeps its WeeWX fields:

    [EcowittGateway]
        [[sensor_map]]
            C0FFEE = 3

A sensor already on that channel is moved to the channel freed. `weectl device --sensor-map` lists
the paired sensors, their IDs and the channels they are reported on.

### ecwLoop.json and MQTT

Each loop packet, after WeeWX has added the fields it calculates (`rain`, `dewpoint`, ...), can be
written to a JSON file and/or published to an MQTT broker (needs the *paho-mqtt* package):

    [EcowittGateway]
        [[loop_json]]
            enable = True
            path = ecwLoop.json      # relative to the web pages folder (HTML_ROOT)
            units = native           # native, us, metric or metricwx
        [[mqtt]]
            enable = True
            host = localhost
            port = 1883
            topic = weewx/ecowitt
            format = json            # json (<topic>/loop), individual (<topic>/<field>) or both
            units = native
            append_units_label = False
            exclude = inTemp, inHumidity   # optional: fields never published

The `EcowittGatewayExport` service in `restful_services` does this in both driver and service mode.
The field names are WeeWX's (`outTemp`, `windSpeed`), with `usUnits` giving the unit system. With
`append_units_label = True` (in either section) each field's unit is added to its name, as the
*weewx-mqtt* extension does, so `outTemp_C`, `windSpeed_mps`, `rain_mm`, `pm2_5_microgram_per_meter_cubed`
and `wh40_batt_count`; `outHumidity`, `windDir`, `UV` and fields without a unit stay as they are.
The label follows `units` (`outTemp_F` with `units = us`).

**Keeping fields off MQTT.** `exclude` in `[[mqtt]]` lists fields that are never published, in any
`format`. Indoor temperature and humidity, for instance, can show when a home is heated or empty,
which may matter on a shared or public broker. Give the fields' WeeWX names (`inTemp`, not
`inTemp_C`), separated by commas. The log lists them when WeeWX starts (`mqtt: not publishing …`).
Only MQTT leaves them out: the loop packets, `ecwLoop.json`, the database and the reports keep them.
With `retain = True` and `format = individual` or `both`, the broker still holds the last value
each excluded field's topic had before. To clear one, publish an empty retained message to it, for
example `mosquitto_pub -h localhost -t weewx/ecowitt/inTemp -r -n`.

### Using another extension's live data or database

Skins and extensions such as weewx-DivumWX write their own live JSON data and keep their own
database for the fields WeeWX has no column for. With one of those, turn off the driver's own
`ecwLoop.json` and additions database, so the same data isn't written twice:

    [EcowittGateway]
        [[loop_json]]
            enable = False
        [[additions]]
            enable = False

then restart WeeWX. The installer asks about both; answer **n** to each. Nothing is lost: every
field the driver produces is still in each loop packet, which is where those extensions read it.
When the extension's database has a column with the conventional name for one of the driver's
readings (`p_dayRain`, `isRaining` …), the driver also gives the reading that name, so it is
stored there. That works with the additions database on or off (see *Conventional names in other
databases* under [Fields, the database and [Accumulator]](#fields-the-database-and-accumulator)).

With the additions database off, skins can't use fields that have no column anywhere, and the
standard Seasons columns (`rainBatteryStatus`, `batteryStatus1` …) are still filled.
`[[mqtt]]` is separate and stays as you set it.

### GW1000

The GW1000 has no local HTTP API; it is read through the Ecowitt TCP API (port 45000). This is
automatic (`api = auto`); set `api = tcp` or `api = http` in `[EcowittGateway]` to choose, and
`tcp_port` if needed. The GW1000 has no SD card, so missed data can only come from Ecowitt.net.

### Catchup

When WeeWX starts it can fetch missed data from the device's SD card or from Ecowitt.net:

    [EcowittGateway]
        [[catchup]]
            source = either          # either, device, net or none
            api_key = ...            # Ecowitt.net API key, for net
            app_key = ...            # Ecowitt.net application key, for net
            align = false            # true: saved at WeeWX's archive_interval times
            start = 2025-01-01       # an empty database: catch up from this date (default: everything)
            mac = AA:BB:CC:DD:EE:FF  # net: the MAC address Ecowitt.net has (default: the gateway's)

`either` tries the SD card first, then Ecowitt.net. The SD card's history files are read from port 81
of the device (`file_port` in `[[catchup]]` changes that, for a device behind port forwarding).
Ecowitt.net keeps 5-minute records for 90 days. Catchup records get the same `[[sensor_map]]` and
`[[limits]]` as live data. The sensor map uses the sensors paired now, so records from before a
sensor was moved to another channel follow it to where it is now.

A long catchup (months of SD card files) can take an hour or more while WeeWX saves the records, and
the device goes on logging meanwhile. So when a catchup took longer than `archive_interval`, the
driver catches up again from the newest record it saved, until a pass is quick or finds nothing new
(at most 10 passes); the log says `Catchup: that took N minute(s): catching up again from …`. Live
data then carries on from there, without a gap.

After a catchup the log says how many records came from where and the time they cover. If their
interval (the SD card's logging interval, or 5 minutes from Ecowitt.net) differs from WeeWX's
`archive_interval`, a warning says so: the records are saved with their own interval, so set the SD
card's interval (WS View Plus app) to match.

By default the records keep the time the device logged them at, which needn't be on WeeWX's
`archive_interval` boundaries: a device logging every 5 minutes at :02, :07 … gives a 13:17 record
where WeeWX, running, would have saved 13:20. To save them at WeeWX's times:

    [EcowittGateway]
        [[catchup]]
            align = true

Each archive interval's records are then combined into one record at the end of the interval, so the
13:17 record (13:12 to 13:17) is saved as 13:20. Records logged more often than `archive_interval`
are combined (averages, the highest gust and rain rate, the last rain total); records logged less
often leave gaps, and a warning says so. The interval in progress when WeeWX starts is left to the
live data. With several gateways (`[[sources]]`) the records are always aligned.

**Ecowitt.net and the MAC address.** Ecowitt.net finds the device by its MAC address, which the
driver asks the gateway for. A gateway with Ethernet and WiFi (GW2000, GW3000) has a MAC address for
each, and if it gives the other one (after a new router, say), Ecowitt.net answers
`40012: Illegal MAC/IMEI Parameter`. The driver then looks at the devices on the account: with only
one, it uses that device's MAC address and the log says so; with more, the log lists them. Set `mac`
in `[[catchup]]` to the one Ecowitt.net shows for the device (its device page on ecowitt.net, or the
log). A catchup that fails is logged and stops; WeeWX carries on with live data.

**A new database.** With an empty database the catchup imports everything the catchup source has:
every history file on the SD card, or the last 90 days from Ecowitt.net. That way the history of a
station that was running before WeeWX goes into the new database. To start from a given date or time
instead, set `start` (local time, `2025-01-01` or `2025-01-01 14:30`). `start` is only used while the
database is empty; after that, catchup carries on from the last record as usual. A first catchup from
a year of SD card files can take a while, and WeeWX starts producing records once it has finished.
The log says where it started:

    Catchup: the database is empty: catching up from the start of what the SD card has

To see what a catchup would fetch, without saving anything:

    weectl device --sd-files                       # the SD card, its interval and its files
    weectl device --catchup-dry-run --since="2026-11-05 14:00" [--catchup-source=device|net|either]

`--since` defaults to 24 hours ago. The dry run ends with the SD card columns the catchup doesn't
read, if there are any: their readings aren't backfilled. A sensor whose column a gateway names in a
way the driver doesn't know shows up there; please report it. SD card column names are matched
whatever their case.

### Limits

`[[limits]]` drops readings outside a minimum and maximum (they become `None`), in loop packets,
catchup records and the data the service adds, for a sensor that sometimes reports nonsense:

    [EcowittGateway]
        [[limits]]
            outTemp = -50, 60                  # in the gateway's units: degree_C
            windGust = , 75                    # no minimum
            outHumidity = 1, 100
            extraTemp1 = -40, 140, degree_F    # with a unit

Without a unit the limits are in the gateway's units (METRICWX: `degree_C`, `meter_per_second`,
`hPa`, `mm`, `mm_per_hour` ...), whatever units your database uses. The first reading dropped for
each field is logged; with `debug = 1`, every one. Fields WeeWX calculates later (`rain`, `dewpoint`
...) are not checked.

### Sensors with no signal

With `ignore_no_signal = True` in `[EcowittGateway]`, the readings of a multi-channel sensor (WN31,
WN34, WN35, WH41, WH51, WH54, WH55) are left out while the gateway reports its signal as 0, until it
is heard again. Its signal, battery and ID are still reported. The log says when a sensor starts and stops being ignored. The default is `False`.

### gateway_online

Each loop packet has a `gateway_online` field: `1` while the gateway is answering. In service mode it
is `0` when the gateway hasn't answered within `max_age` seconds (default 60). (In driver mode WeeWX
gets no loop packets at all while the gateway is unreachable.) To archive it, add the column; its
average over an archive interval is then the fraction of the time the gateway was online:

    weectl database add-column gateway_online --type=REAL

### Radiation

The gateway shows its light sensor's reading as solar radiation (W/m²) or as illuminance (lux,
or foot-candles), as set in the WS View Plus app; the two are the same reading converted with
Ecowitt's factor (126.7 lux per W/m²). The driver records it both ways, whatever the gateway is set
to: WeeWX's `radiation` (W/m²), which standard skins show and WeeWX needs to work out
evapotranspiration (`ET`), and `illuminance` (lux). `weectl device --live-data` shows both. To record
only `illuminance`:

    [EcowittGateway]
        radiation_from_illuminance = False

It applies to loop packets and catchup records, and `[[limits]]` can check it. It is off if
`radiation` is mapped to a gateway field in your field map settings.

### Fields, the database and [Accumulator]

**Storing fields in the database.** Every mapped field is in each loop packet (and in `ecwLoop.json`
and MQTT), but WeeWX only archives, and so only shows in reports and graphs, the fields the database
has a column for. The standard database (`wview_extended`) has columns for the common ones, such as
`outTemp`, `inTemp`, `pressure`, `rainRate`, `illuminance`, `UV`, `pm2_5`, `pm10_0`, `co2`,
`extraTemp1`–`8`, `soilMoist1`–`4`, `leafWet1`–`2` and `barometer` (`rain` and `dewpoint` are
calculated by WeeWX). The Ecowitt-specific fields (`t_rainday`, `wh40_batt`, `pm2_52`,
`gateway_online_garden` …) have no column there.

**Pressure and barometer.** The gateway's indoor sensor gives two pressures: `pressure` is the
absolute (station) pressure and `relbarometer` the relative (sea-level) pressure, as set by the
gateway's barometer calibration. The driver also puts the relative pressure in `barometer`, the
field the standard skins show, so the reports have the same barometer as the gateway and
Ecowitt.net. This matters most for a gateway with no outdoor sensor: WeeWX can only work out
`barometer` from `pressure` with the outdoor temperature (`outTemp`), so without one `barometer`
would be empty, and the reports would show indoor temperature and humidity but no pressure. To
have WeeWX work out `barometer` from `pressure` instead (it needs `outTemp` and the station
altitude):

    [StdWXCalculate]
        [[Calculations]]
            barometer = software

If `barometer` or `relbarometer` is set in your field map settings, the driver leaves `barometer`
to them (and to WeeWX).

**The additions database.** With `[[additions]] enable = True` (the installer asks, default yes),
the `EcowittAdditions` service archives the driver's fields of each archive record, live and
catchup, that the station's database has no column for in a database of their own,
`ecowitt_additions.sdb` (next to `weewx.sdb`). Only this driver's fields are kept: those in its
field map (with your `[[field_map_extensions]]` names), `gateway_online`, and those WeeWX works out
from them with `[[Delta]]` (`t_rain`, `p_rain`). Fields other extensions add to the archive record
(MQTT subscriptions, filepile …) are left to them, archived or not as you set them up; to keep some
of them here as well, name them in `[[additions]] extra_fields = field1, field2`
(`extra_fields = all` keeps every field the station's database has no column for). It needs no setting up: a column, with its daily summary, is added the first time a
field has a value, so a sensor paired later gets its columns then, and sensors that aren't paired
add none. Only numbers are stored. Skins, the Seasons skin included, and plots use the fields by
name as if they were in the station's database (the service registers a WeeWX xtype that looks up
fields the station's database has no column for in the additions database):

    $current.t_rainday
    $day.wh40_batt.min
    $week.pm2_52.avg

so to show one in Seasons, add it to the lists in its `skin.conf` (`observations_current`,
`observations_stats`, or `sensor_batteries` for a 0/1 status). `$day($data_binding='ecowitt_binding')`
works too.

**Standard columns first.** The standard columns the Seasons skin shows in *Sensor Status* are
filled from the driver fields with the same purpose, so they work without any skin changes:

| Station database column | Driver field |
|---|---|
| `inTempBatteryStatus` | `wh25_batt` (or `wn32_batt`) |
| `outTempBatteryStatus` | `wh26_batt`, `wn32p_batt` or `wh69_batt` (the gateway's one outdoor sensor) |
| `rainBatteryStatus` | the WH40's battery level |
| `hailBatteryStatus` | the WS90's battery level (its piezo rain gauge) |
| `windBatteryStatus` | the WS80, WS85, WS90 or WH68's battery level |
| `batteryStatus1`–`8` | `wn31_ch1_batt`–`wn31_ch8_batt` |
| `signal1`–`8` | `wn31_ch1_sig`–`wn31_ch8_sig` |
| `lightning_distance` | `lightningdist` |

The `*BatteryStatus` columns are WeeWX's 0 (OK) or 1 (low). The WH40, WS80/85/90 and WH68 report a
level instead (0–5, where 0 or 1 is low, 6 on DC power), so their column gets the status and the
level stays in the driver's field (`wh40_batt` …); the other fields are renamed to the column. A
column is used only if it is in the station's database and no field map setting maps it to
something else, and the driver field isn't mapped differently from the default in a field map
setting (a setting the same as the default map, as an earlier version's full `[[field_map]]` has,
doesn't count). A driver field that has a column of its own in the station's database (an earlier
version may have added `wn31_ch1_batt`) is kept and copied to the standard column, so both fill. The
columns used are logged at startup; `weectl device --active-map` lists them and says why any are
not used, and `weectl device --live-data` says why when it shows a reading under the driver's name.
Set `[[additions]] use_station_columns = False` to keep the driver's names (this works with or
without the additions database).

**Conventional names in other databases.** Some extensions keep their own database for fields WeeWX
has no column for, and name the columns as other drivers do. DivumWX's `divumwx_extras.sdb`, for
example, has `p_dayRain` and `isRaining`. The driver looks at the columns of every database in
`[DataBindings]`. When one has a column with the conventional name for one of its readings, the
driver also puts the reading in each loop packet under that name, so that extension stores it. The
driver's own field stays too, because `[[Delta]]` and the other fields use it:

| Conventional name | Driver field |
|---|---|
| `p_rainRate`, `p_hourRain`, `p_dayRain`, `p_weekRain`, `p_monthRain`, `p_yearRain` | `p_rainrate`, `p_rainhour`, `p_rainday`, `p_rainweek`, `p_rainmonth`, `p_rainyear` |
| `hourRain` | `t_rainhour` |
| `isRaining` | `is_raining` |
| `lightning_last_det_time` | `lightningdettime` |

`dayRain`, `weekRain`, `monthRain`, `yearRain`, `stormRain` and `p_stormRain` aren't on the list:
extensions with those columns work them out themselves. Fields with a column in another extension's
database are left to it, not stored in the additions database too. `[[additions]]
[[[column_map]]]` adds names or changes them (`name = driver field`), and `[[additions]]
other_bindings` limits which bindings are looked at (`none` for none). The names used are logged at
startup and listed by `weectl device --active-map`. With such an extension you can turn off the
driver's own `[[loop_json]]` and `[[additions]]`: the extension gets every field from the loop
packets.

The database is set in `[DataBindings] [[ecowitt_binding]]` and `[Databases] [[ecowitt_sqlite]]`
(SQLite; point the binding at a MySQL database instead if you use one). Uninstalling leaves the file.

To store a field in the station's own database instead, add a column there (stop WeeWX first); from
then on the field is archived there, not in the additions database:

    weectl database add-column wh40_batt --type=REAL

`weectl device --active-map` lists the fields your sensors fill.

Before 2.1.5 the additions database kept other extensions' fields too. Their columns stay but no
longer fill; to remove them, stop WeeWX and drop them from the additions database:

    weectl database drop-columns mqtt_attic_temp lake_level --binding=ecowitt_binding

**WH52 soil sensor** (moisture, temperature and EC). The gateway puts a WH52 on its soil moisture
channels and lists it as a WH51, so its moisture is `soilMoistN` and its battery and signal
`wh51_chN_volt`, `wh51_chN_batt` and `wh51_chN_sig`, as for a WH51 on channel N. Its soil
temperature is `soilmTempN` and its electrical conductivity `soilECN` (µS/cm; no value while the
sensor gives 4095, out of the soil), the names weewx-EcowittGateway 1.0 used. `wview_extended` has no
columns for these two: add them (`weectl database add-column soilmTemp1 --type=REAL`, and
`soilEC1`), or store them in the additions database, or rename them with `[[field_map_extensions]]`
(`soilTemp5 = ch_ec.1.temp`) where the skin expects another name. The `[[sensor_map]]` moves all
three readings together. Versions 2.0.0 to 2.3.2 gave no readings at all for a WH52.

**Battery and signal fields** are named after the sensor, with the channel for multi-channel
sensors: `wh40_batt`, `ws90_sig`, `wn31_ch2_batt`, `wh51_ch3_sig`, and `_volt` for a battery voltage
(`wh51_ch3_volt`, `ws90_volt`, `wh40_volt`). The WS69 sensor array is `wh69` (the name the gateway
uses). The WH68's and WS80's battery voltages (`wh68_volt`, `ws80_volt`) come from the gateway's TCP
API (port 45000), which GW2000 and GW3000 gateways answer as well as the HTTP API; the HTTP API gives
only a level (0–5) for them. They are read every 5 minutes; if the TCP API doesn't answer, the log
says so once and those two fields are left out. An early WH40 sends no battery data: the HTTP API
gives a level of 0 with no voltage for it, the TCP API a fixed 1.6 V, so `wh40_batt`, `wh40_volt`
and `rainBatteryStatus` have no value and `weectl device --sensors` shows `battery: --`.

**Last lightning strike time** (`lightningdettime`) comes from the TCP API too, where the gateway
answers it: the HTTP API gives it as local time with no UTC offset, which isn't the offset in effect
on the strike's date (a summer strike read in winter is in standard time). The TCP API is asked at
startup and after each strike. If it doesn't answer, the log says so once and the HTTP API's time is
read with the UTC offset in effect now.

Each sensor's received signal strength is in
`<sensor>_rssi` (dBm, eg `wh40_rssi`, `wn31_ch1_rssi`), beside its signal (0–4) in `<sensor>_sig`.
`weectl device --sensors` shows each sensor's signal, rssi, battery and, where there is one,
voltage:

    WH40       sensor ID: C79F           signal: 4 rssi: -56 battery: 5 (1.6V) (OK)

**Station fields.** Each loop packet also has the gateway's firmware (`stationtype`, eg
`GW3000B_V1.2.5`), its model (`model`, `GW3000B`), its Wi-Fi access point name (`apName`), the rain
gains (`gain0` for the tipping gauge, `gain1`–`gain5` for the piezo gauge's five rain-rate bands),
its free memory (`heap_free`, bytes) and how long it has been running (`runtime`, seconds). All but
`heap_free` and `runtime` are read every 10 minutes. `stationtype`,
`model` and `apName` are text: WeeWX keeps their last value in an archive record (the driver's
`[Accumulator]` entries, `accumulator = firstlast`), and they aren't stored in a database.

**PM2.5 and air-quality sensors:**

| Sensor | WeeWX fields |
|---|---|
| WH41/WH43 (PM2.5), channel 1 | `pm2_5`, `pm2_51_24h_avg` (24-hour average), `pm25_ch1_real` (AQI), `pm25_ch1_24h` (24-hour AQI), `wh41_ch1_batt`, `wh41_ch1_sig` |
| WH41/WH43, channel *n* = 2–4 | `pm2_5`*n*, `pm2_5`*n*`_24h_avg`, `pm25_ch`*n*`_real`, `pm25_ch`*n*`_24h`, `wh41_ch`*n*`_batt`, `wh41_ch`*n*`_sig` |
| WH45/WH46, CO2 | `co2` (ppm), `co2_24h_avg` |
| WH45/WH46, PM2.5 | `pm2_55`, `pm2_55_24h_avg`, `pm25_co2_real` (AQI), `pm25_co2_24h` (24-hour AQI) |
| WH45/WH46, PM10 | `pm10_0`, `pm10_24h_avg`, `pm10_co2_real`, `pm10_co2_24h` |
| WH46 only, PM1.0 and PM4.0 | `pm1_0`, `pm1_0_24h_avg`, `pm1_co2_real`, `pm1_co2_24h`; `pm4_0`, `pm4_0_24h_avg`, `pm4_co2_real`, `pm4_co2_24h` |
| WH45/WH46, its own temperature and humidity | `co2_temp`, `co2_humidity` |
| WH45/WH46, sensor | `wh45_batt`, `wh45_sig` |
| Console or gateway with its own CO2 sensor | `co2_in`, `co2_in_24h_avg` |

Of these, `pm2_5`, `pm10_0`, `pm1_0` and `co2` have columns in the standard database; the rest
(the AQIs, the 24-hour averages, PM4.0 and the WH45/WH46's temperature and humidity) go to the
additions database (the standard database has no AQI column; the `_real` and `_24h` fields are the
AQIs the gateway calculates). Without a WH41/WH43 on channel 1, `pm2_5` is filled from the WH45/WH46,
so one PM2.5 sensor shows up in the standard skins either way (not if `pm2_5` or `pm2_55` has been
mapped to something else). Likewise `co2` is filled from `co2_in` when there is no WH45/WH46. To use the WH45/WH46 for
`pm2_5` with a WH41/WH43 on channel 1 too:

    [EcowittGateway]
        [[field_map_extensions]]
            pm2_5 = co2.PM25             # the WH45/WH46; pm2_55 is then empty
            pm2_51 = ch_pm25.1.PM25      # channel 1, in a field of its own (add the column)

**The [Accumulator] section.** The installer adds an `[Accumulator]` entry for each field that
shouldn't be averaged over an archive interval: counts (`t_rain`, `p_rain`,
`lightning_strike_count`) are totalled, and battery and signal states, running rain totals, the
lightning count, distance and time, `daymaxwind`, `windDir10` and 24-hour AQIs keep their last value.
Entries for fields you don't have do no harm. Installing as the station driver, or
`weectl station reconfigure`, removes the entries that `ecowitt_http.py` or an earlier
weewx-EcowittGateway extension added for names this driver never produces (only those still as they
were added, and not ones named in your field map settings), and changes a `lightningcount` entry of
`sum` to `last`: here `lightningcount` is the gateway's running count. As a service nothing is removed, since the station's own driver may use
those names.

### Several gateways

The driver can read two or more gateways at once, for example a GW2000 in the house and a WS3900
console in the garden, and merge them into one stream of loop packets. If one gateway stops
answering, the others carry on. The installer asks for other gateways after the first one and
writes `[[sources]]`; you can also set it up or change it by hand:

    [EcowittGateway]
        driver = user.weewx-ecowittGateway
        poll_interval = 20              # settings here apply to every gateway
        max_age = 60                    # how old a gateway's data may be and still be used (seconds)
        source_priority = house, garden # which gateway wins; default: the order below

        [[sources]]
            [[[house]]]
                ip_address = 192.168.1.100
                [[[[sensor_map]]]]          # sensor IDs belong to one gateway
                    C0FFEE = 2
            [[[garden]]]
                ip_address = 192.168.1.101
                poll_interval = 30          # any setting can be changed for one gateway
                [[[[catchup]]]]
                    source = none

        [[priority]]                        # per field; overrides source_priority
            outTemp = garden, house
            soil* = garden                  # a prefix ending in * covers soilMoist1, soilTemp2 ...

With no `[[sources]]` section (or only one gateway in it) the driver uses `ip_address` as before, and
nothing below applies. A gateway can be left out with `enabled = False`.

**How the data is merged.** Each gateway is polled by its own thread, so a gateway that doesn't
answer never holds up the others. Each field comes from the first gateway in its priority order whose
latest data is no older than `max_age` and has a value for the field. Readings dropped by `[[limits]]`
or `ignore_no_signal` count as no value, so the next gateway's reading is used instead. Every gateway
inherits the settings of `[EcowittGateway]` (subsections such as `[[limits]]` and `[[field_map]]` are
merged with its own) and can override any of them, except `[[sensor_map]]`, which has to be given
for each gateway. `[[loop_json]]` and `[[mqtt]]` export the merged packets.

**Rain and lightning.** WeeWX works out rain from a gauge's running total (`t_rainyear`,
`p_rainyear`) and lightning strikes from `lightningcount` (see [Rain source](#rain-source)). Two
gateways that hear the same gauge each keep their own total, and the totals differ (a gateway paired
later, or set by hand, has a lower year total), so taking the total from one gateway and then another
would look to WeeWX like a downpour or a counter reset. With several gateways these totals are
merged: the merged total starts at the first gateway's total and rises by the rise of one gateway's
total at a time, the first in the field's priority order. If that gateway goes quiet for `max_age`
seconds, the next one takes over without counting any period twice; the rain it reported while
waiting is added when it takes over. WeeWX's `[StdWXCalculate] [[Delta]]` settings stay as the
installer wrote them. So long as the first gateway counts, the merged total is that gateway's own
total. It follows that gateway's resets (the new year for rain, midnight for lightning). Every
`[[Delta]]` input is merged this way, as are `t_rainyear`, `p_rainyear` and `lightningcount`.

**When every gateway is out of contact.** WeeWX only fills missed archive records at start-up
(catchup). If every gateway is silent for longer than `archive_interval`, the driver stops sending
loop packets until they're all back (or `max_gap_wait` has passed). It then makes WeeWX restart the
driver, so catchup fills the outage from the gateways' SD cards or Ecowitt.net. No loop packets are
sent while waiting, because the first archive record written after the outage would stop catchup
from going back any further. An outage of just one gateway can't be filled afterwards: the others
keep producing archive records.

| Option | Default | Description |
|---|---|---|
| `gap_mode` | `restart` | `restart`: restart for catchup after an outage of every gateway. `none`: don't. |
| `max_gap_wait` | `3600` | Seconds to wait for every gateway to come back before restarting anyway. |
| `min_restart_interval` | `900` | Don't restart again within this many seconds of the last restart. |

**Catchup.** At start-up each gateway's history (`[[catchup]]`, which each gateway can override) is
combined into `archive_interval` records: averages for most fields, the maximum for gusts and rain
rates, vector averages for wind directions and the latest value for totals. The records of all the
gateways are then merged by the same priorities as loop packets, and the totals are merged as above,
so the rain WeeWX works out is counted once and the loop packets carry on from the last record. With
an empty database, each gateway's whole history (or its history from `[[catchup]] start`) is merged
the same way (see [Catchup](#catchup)).

**Sensors paired to different gateways.** A gateway can take only so many sensors of a kind (eight
WN31s, say), and some sensors can't be paired to the same gateway at once. With two gateways, each
with its own sensors, give the second gateway's sensors other fields with its own
`[[[[field_map_extensions]]]]`, so that they don't share the first gateway's fields:

    [EcowittGateway]
        [[sources]]
            [[[house]]]
                ip_address = 192.168.1.100          # WN31s on channels 1 to 8: extraTemp1 to extraTemp8
            [[[shed]]]
                ip_address = 192.168.1.101
                [[[[field_map_extensions]]]]        # its WN31s on channels 1 and 2
                    extraTemp17 = ch_aisle.1.temp
                    extraHumid9 = ch_aisle.1.humidity
                    extraTemp18 = ch_aisle.2.temp
                    extraHumid10 = ch_aisle.2.humidity

A reading given another field in `[[field_map_extensions]]` leaves its default field: the shed's
channel 1 is `extraTemp17` only, and never fills `extraTemp1`, even when the house gateway's channel
1 has no reading. Pick fields the default map doesn't use: `extraTemp9` to `extraTemp16` are the
WN34s', so the free ones start at `extraTemp17` and `extraHumid9`. Fields that aren't in the database
schema need adding to it (see
[Fields, the database and [Accumulator]](#fields-the-database-and-accumulator)). Run directly, the
driver file shows a gateway's field map with your changes (`--driver-map --source=shed`), and the
service's (`--service-map`); `--default-map` lists the names of every reading.

**The driver and the service together.** The service can also read a different gateway from the
driver's, without `[[sources]]`: it reads `[EcowittHttpService]` if there is one, and
`[EcowittGateway]` only if there isn't. It then adds the fields the driver's loop packet hasn't got.
Give it a `[[field_map]]` or `[[field_map_extensions]]` of its own as above, so that its sensors go
to fields of their own:

    [Station]
        station_type = EcowittGateway
    [EcowittGateway]
        driver = user.weewx-ecowittGateway
        ip_address = 192.168.1.100
    [EcowittHttpService]
        ip_address = 192.168.1.101
        [[field_map_extensions]]
            extraTemp17 = ch_aisle.1.temp
    [Engine]
        [[Services]]
            data_services = user.weewx-ecowittGateway.EcowittHttpService

`[[sources]]` is the better choice for two gateways: it merges their catchups and rain totals, and
carries on with the other gateway when one stops answering. The service only adds live readings and
has no catchup.

**Fields.** `gateway_online` is `1` while any gateway is answering; `gateway_online_<name>` is `1`
while that gateway has answered within `max_age` seconds, otherwise `0`.

**Commands.**

    weectl device --sources                        # the gateways, in priority order, and whether they answer
    weectl device --live-data --source=garden      # any other command, for one gateway
    weectl device --catchup-dry-run --since=2026-11-06   # the merged catchup records of all the gateways

Without `--source`, commands about one gateway use the first one. `--catchup-dry-run` (and, run
directly, `--test-driver`, `--test-service` and `--weewx-fields`) use all of them unless `--source` is
given. Add `merge` to `debug` to log which gateway each field came from.

**Service mode.** The service merges several gateways in the same way, then adds the fields the main
driver hasn't set.

**Moving from weewx-ecowitt-multi.** The multi-gateway merge follows the design of
[weewx-ecowitt-multi](https://github.com/mKainzbauer/weewx-ecowitt-multi) by mKainzbauer. Its
settings mostly carry over:

| weewx-ecowitt-multi (`[EcowittMulti]`) | This driver (`[EcowittGateway]`) |
|---|---|
| `driver = user.ecowitt_multi`, `station_type = EcowittMulti` | `driver = user.weewx-ecowittGateway`, `station_type = EcowittGateway` |
| `host`, `port` | `ip_address` (`host` and `port` are also accepted) |
| `history = auto \| sd \| cloud \| none` | `[[[[catchup]]]] source = either \| device \| net \| none` (`history` is also accepted) |
| `type = http` | (always the HTTP API, or the TCP API for a GW1000) |
| `source_priority`, `[[priority]]` with `prefix*` | the same |
| `cache_max_age` | `max_age` (default `60` seconds rather than `archive_interval`) |
| `gap_mode`, `max_gap_wait`, `min_restart_interval` | the same |
| `diagnostic_fields` | `gateway_online_<name>` is always included |

Not carried over: MQTT sources (`type = mqtt`), the sensor catalog and the Ecowitt database schema,
`poll_mode = auto` (every gateway is polled all the time) and the default plausibility limits for
every unit group (`[[limits]]` sets limits per field instead).

### Unattended install

Every installer question can be answered with an `ECOWITT_*` environment variable, so an install can
be scripted (for example in a Vagrant or Ansible provisioner):

    sudo ECOWITT_NO_PROMPT=yes ECOWITT_IP_ADDRESS=192.168.1.100 ECOWITT_MODE=driver \
        weectl extension install --yes weewx-ecowittGateway-2.3.2.zip

Questions without a variable take their default (the existing setting where there is one), and the
installer prints each answer and where it came from. A variable with a value the installer cannot
use stops it before anything is changed. `ECOWITT_NO_PROMPT=yes` stops it asking anything, even at a
terminal. [INSTALL.md, section C](INSTALL.md#c-unattended-scripted-install) lists every variable with
its default, and has Vagrant and Ansible examples and a troubleshooting table.

### Logging

With `debug = 1` in `weewx.conf` the driver logs its settings at startup, the size of the field map,
and, after the first poll, the **active field map**: the field map entries your gateway is filling
(the sensors it has found), not the whole map of over 200 entries. Fields that appear later (a
sensor added, or back in range) are logged when they appear. `weectl device --active-map` shows the
same list at any time.

| Option in `[EcowittGateway]` | Default | |
|---|---|---|
| `log_next_update` | `True` | With `debug` set, log `Next update in N seconds` after every poll. Set it to `False` to keep debug logging without these lines. |
| `debug` | none | Extra logging for particular areas, any of `rain`, `wind`, `loop`, `sensors`, `parser`, `catchup`, `collector`, `merge` (several gateways: where each field came from), eg `debug = rain, wind`. `loop` logs every packet. |

The whole field map is logged with `debug = 2`. Long log lines (the field map, and packets with
`debug = loop`) are split over numbered lines of about 3,000 characters, marked `(part 1 of 3)` and
so on, because syslog daemons cut longer messages off (rsyslog's default limit is 8 kB).

## Upgrade Instructions

### From Gary Roderick's ecowitt_http.py

Install weewx-ecowittGateway as above, **without uninstalling ecowitt_http.py first**: uninstalling
it deletes its `[EcowittHttp]` section of `weewx.conf` and the `[StdWXCalculate]` and `[Accumulator]`
entries it added, which this driver uses too. The installer:

- moves `[EcowittHttp]`, with your settings, to `[EcowittGateway]`;
- changes `station_type` and the service lists to the new names;
- removes `ecowitt_http.py` and its extension record (`Ecowitt_HTTP` in `weectl extension list`).

Your rain configuration is kept: the installer offers the gauge `rain` already comes from.

The driver also reads `[EcowittHttp]` if there is no `[EcowittGateway]` section.

### From an earlier weewx-EcowittGateway extension

Install weewx-ecowittGateway over it as above, **without uninstalling it first** (uninstalling
deletes the `[EcowittGateway]` section). The installer:

- points `driver` and the service lists at `user.weewx-ecowittGateway` and removes the old file
  (`bin/user/weewx-EcowittGateway.py`) and extension record, whatever name it was recorded under, so
  `weectl extension list` shows only `weewx-ecowittGateway`;
- keeps your settings: the Ecowitt.net API and application keys move into `[[catchup]]`, and
  WeeWX's rule for `rain` is set from `rain_source` (`both` means `tipping`: the piezo gauge goes to
  `p_rain`);
- removes the `[Accumulator]` entries for fields this driver doesn't produce (see
  [Fields, the database and [Accumulator]](#fields-the-database-and-accumulator));
- records `radiation` as well as `illuminance` (see [Radiation](#radiation)) unless your settings
  say otherwise.

The field names this driver records may differ from the columns your database has:
`weectl device --active-map` lists them. To keep a column filling, map the gateway field to it in
`[[field_map_extensions]]` (for example `batteryStatus1 = wn31.ch1.battery`; the field's default name
is then empty). To keep a column's history under a new name, stop WeeWX, back up the database and
rename the column: `weectl database rename-column OLD_NAME NEW_NAME`. Check the log after restarting.

### Later 2.x versions

Install the new version as per the [Installation Instructions](#installation-instructions) above.

## Support

General support issues for the Ecowitt Gateway driver should be raised in the Google Groups [weewx-user forum](https://groups.google.com/g/weewx-user "Google Groups weewx-user forum"). The weewx-ecowittGateway [Issues Page](https://github.com/Millardiang/weewx-ecowittGateway/issues "weewx-ecowittGateway Issues") should only be used for specific bugs in the Ecowitt Gateway driver code. It is recommended that even if an Ecowitt Gateway driver bug is suspected users first post to the Google Groups [weewx-user forum](https://groups.google.com/g/weewx-user "Google Groups weewx-user forum").

## Licensing

weewx-ecowittGateway is licensed under the [GNU Public License v3](LICENSE).

- Copyright (C) 2024-25 Gary Roderick: the Ecowitt local HTTP API driver (`ecowitt_http.py`), on
  which 2.0.0 is built.
- Copyright (C) 2026 Ian Millard: weewx-ecowittGateway 2.0.0 and later.
- Copyright (C) 2026 mKainzbauer: [weewx-ecowitt-multi](https://github.com/mKainzbauer/weewx-ecowitt-multi),
  whose design the multi-gateway merge (priorities, counting rain across gateways, restarting for
  catchup after an outage, merged catchup) follows.