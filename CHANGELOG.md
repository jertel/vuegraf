# 1.TBD.TBD

## Breaking changes
- TBD

## New features
- TBD

## Other changes
- TBD

# 1.11.0

## Breaking changes
- None

## New features
- Added image to GHCR - @jertel
- Added support for writing directly to VictoriaMetrics, configured via a `victoriaMetrics` section. May replace InfluxDB or run alongside it, in which case each database receives only the data points it is missing - @clara-j
- Added optional per-level Net Balance series for nested devices (plugs, subpanels) and virtual groupings such as split-feed services, for live and historical hourly/daily data. Off unless an account sets `hierarchyEnabled` or `hierarchyAccountTotal`, or a device declares a `parent` or `virtual`; existing series are unchanged. A whole-account `<account> Panel` total is written only with `hierarchyAccountTotal`. Tolerance, abort and warning interval are set with `hierarchyBalanceEpsilonWatts`, `hierarchyNegativeBalanceAbort` and `hierarchyWarnIntervalSecs`.

## Other changes
- Added missing DetailedDataEnabled variable values: Day, Hour - @jertel
- Fixed hourly and daily averages being collected only for the first account when more than one account is configured: each account now tracks its own hour and day rollover.
- Fix minute-history backfill loop wedging permanently when a channel's parent has no historical minute data (negative cache with 1h TTL; invisible to channels that have data). - [#209](https://github.com/jertel/vuegraf/issues/209) - @MMeffert
- Upgraded third-party dependencies (`pyemvue` 0.19.2, `influxdb_client` 1.50.0, `paho-mqtt` 2.2.0, `requests` 2.34.2, and dev/test tools) 
- Updated Python build/test target to 3.15 (`python_requires >= 3.13`)

# 1.10.1

## Breaking changes
- None

## New features
- None

## Other changes
- Emporia API change caused Vuegraf to fail to start. Removed unnecessary API call. - @jertel

# 1.10.0

## Breaking changes
- None

## New features
- Added support for writing events to MQTT as well as Influx. - [#201](https://github.com/jertel/vuegraf/pull/201) - @markfickett

## Other changes
- Fixed encoded characters in influxdb dashboard import - [#191](https://github.com/jertel/vuegraf/pull/191) - @toosmooth
- Upgraded influxdb_client and pyemvue libraries - @jertel

# 1.9.0

## Breaking changes
- None

## New features
- Support defining channel mapping use a dictionary in addition to existing list/index method - [#181](https://github.com/jertel/vuegraf/pull/181) - @brodjieski

## Other changes
- Complete refactor of the application for improved maintainability - @jertel

# 1.8.0

## Breaking changes
- None

## New features
- Refactor and improve history and detailed data collection including consistent timezone usage - @cooldil
- Add --dryrun CLI arg for skipping writes to InfluxDB - @garthwebb
- New configuration option to include station_name field in all new InfluxDB datapoints, to distinguish similarly named channel devices within a single account - @garthwebb

## Other changes
- Upgrade to pyemvue 0.18.7 - @jertel
- Upgrade to influxdb_client 1.48.0 - @jertel
- Upgrade to influxdb 5.3.2 - @jertel
- Fix --debug CLI arg error when using InfluxDB v1 - @garthwebb

# 1.7.2

## Breaking changes
- None

## New features
- None

## Other changes
- Fixed daily metric collection after a new month cycles - @cdolghier
- Upgrade to pyemvue 0.18.1 - @jertel

# 1.7.1

## Breaking changes
- None

## New features
- None

## Other changes
- Added --debug arg to dump all points to console prior to sending to the database - @jertel
- On startup the new detailedDataHousesEnabled and detailedDataSecondsEnabled values will be printed to console - @jertel
- On startup the version will be printed to console - @jertel
- Fixed issue when hourly and historic data was collected it was discarding the previous minute data - @jertel
- Removed unused --quiet arg - @jertel
- Removed unnecessary --version arg - @jertel
- Refactored --verbose flag to properly use logging level - @jertel
- Removed unnecesary, duplicated queries - @jertel

# 1.7.0

## Breaking changes
- None

## New features
- Added `detailedDataSecondsEnabled` and `detailedDataHoursEnabled` to selectively fetch one or (or both) seconds- and hours- resolution data iff `detailedDataEnabled` = `true`
- Added `timezone` config to allow configuring the timezone according to which end-of-day is calculated.

## Other changes
- Fixed `--resetdatabase` (broken in 1.6.1)

# 1.6.1

## Breaking changes

- None

## New features

- None

## Other changes

- Upgrade to Python 3.12.1, replace deprecated datetime invocations - [#141](https://github.com/jertel/vuegraf/pull/141) - @jertel
- Fixed extractDataPoints to recurse correctly for nested devices - [#140](https://github.com/jertel/vuegraf/pull/140) - @cdolghier

# 1.6.0

## Breaking changes
- Replaced Minute with Hour as normal interval since history is limited to 7 days from Emporia on minute data
- argparse libary was added, must run `pip install -r requirements.txt` again in the src directory  (or pip3 based on install)

## New features
- Hour / Day historic data retrieval: allows for history of up to two years to be pulled. Assists in clean numbers/graphs to see daily monthly usage to compare against utilities reports.  
- Hour data runs with the get details time, default is 1 hour (3600 seconds).  Based on when the program is started, you may be almost 2 hours behind for get hour.
- Moved one-time parameters out of the json config file. Those parameters are now specified as command line arguments (--historydays, --resetdatabase).

## Other changes
- Started Changelog for this and future releases
- Added project metadata to `vuegraf.py`, values can be updated through github automations
- Added command line pairing with help syntax for all values, via argparse lib.
- Updated `requirements.txt` and setup.py with `argparse>= 1.4.0`
- Updated `vuegraf.json.sample` as history and reset database was moved to command line
- Updated Readme.md with above changes
- ran pylint and fixed
    Quote delimiter consistency to all '
    Whitespaces
    Extra lines

With special thanks to @gauthig for initiating these 1.6.0 changes!
