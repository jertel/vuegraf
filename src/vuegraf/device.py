# Copyright (c) Jason Ertel (jertel).
# This file is part of the Vuegraf project and is made available under the MIT License.

# Contains logic relating to Emporia Vue devices and channels.

import logging
from pyemvue import PyEmVue

from vuegraf.config import getConfigValue


logger = logging.getLogger('vuegraf.device')


def populateDevices(account):
    deviceIdMap = {}
    account['deviceIdMap'] = deviceIdMap
    channelIdMap = {}
    account['channelIdMap'] = channelIdMap
    devices = account['vue'].get_devices()
    for device in devices:
        # Only map the primary device. We get two device entries per device. The first contains all the
        # device details and has a single 1,2,3 channel for the mains. The second does not have the device
        # details but has the other channels for the individual circuits. So we use the (base) device with
        # an non-blank device name attribute as the map entry.
        if device.device_gid not in deviceIdMap and len(device.device_name) > 0:
            deviceIdMap[device.device_gid] = device

        for chan in device.channels:
            key = '{}-{}'.format(device.device_gid, chan.channel_num)
            if chan.name is None and chan.channel_num == '1,2,3':
                chan.name = device.device_name
            channelIdMap[key] = chan
            logger.info('Discovered new channel: {} ({})'.format(chan.name, chan.channel_num))


def lookupDeviceName(account, device_gid):
    if device_gid not in account['deviceIdMap']:
        populateDevices(account)

    deviceName = '{}'.format(device_gid)
    if device_gid in account['deviceIdMap']:
        deviceName = account['deviceIdMap'][device_gid].device_name
    return deviceName


def lookupChannelName(account, chan):
    if chan.device_gid not in account['deviceIdMap']:
        populateDevices(account)

    deviceName = lookupDeviceName(account, chan.device_gid)
    name = '{}-{}'.format(deviceName, chan.channel_num)

    try:
        num = int(chan.channel_num)
        if 'devices' in account:
            for device in account['devices']:
                if 'name' in device and device['name'] == deviceName:
                    if 'channels' in device:
                        if isinstance(device['channels'], list) and len(device['channels']) >= num:
                            name = device['channels'][num - 1]
                            break
                        elif isinstance(device['channels'], dict):
                            name = device['channels'][str(num)]
                            break
    except Exception:
        if chan.channel_num == '1,2,3':
            name = deviceName

    return name


def initDeviceAccount(config, account):
    if 'vue' not in account:
        account['vue'] = PyEmVue()
        account['vue'].login(username=account['email'], password=account['password'])
        logger.info('Emporia Login completed sucessfully')
        populateDevices(account)

        account['hierarchy'] = buildAccountHierarchy(config, account)
        if account['hierarchy'] is not None and not (getConfigValue(config, 'detailedDataHoursEnabled') or
                                                     getConfigValue(config, 'detailedDataDaysEnabled')):
            logger.warning('Account "{}" has a device hierarchy, but detailedDataHoursEnabled and detailedDataDaysEnabled '
                           'are both off, so Net Balances will only be written by --historydays'.format(account.get('name')))


def buildAccountHierarchy(config, account):
    # Imported here because the hierarchy names its nodes with the lookups above.
    from vuegraf.hierarchy import buildHierarchy, isHierarchyConfigured
    if not isHierarchyConfigured(account):
        return None
    return buildHierarchy(account, seriesIncludeDevice=bool(getConfigValue(config, 'addStationField')))


def refreshHierarchy(config, account, usages):
    """Re-reads the devices and rebuilds the tree, after the usages response showed nesting
    the tree does not have. Returns True if the tree now matches that response, and False
    otherwise, in which case Net Balances should be skipped for the period.

    If the rebuild fails, the previous device maps and tree are kept so raw collection
    continues and the next rollup retries. If it succeeds but get_devices() still disagrees
    with the usages response (the two endpoints can briefly differ just after a move in the
    app, or the device can be moved between the two calls), the new tree is kept but not
    trusted for this period: Emporia deducted by the nesting in the response. The next
    rollup compares again.
    """
    from vuegraf.hierarchy import nestingChanged
    previous = {key: account.get(key) for key in ('deviceIdMap', 'channelIdMap')}
    try:
        populateDevices(account)
        account['hierarchy'] = buildAccountHierarchy(config, account)
    except Exception as error:
        account.update(previous)
        logger.error('Device nesting changed in account "{}", but the hierarchy could not be rebuilt, so Net Balances '
                     'are skipped until the nesting matches: {}'.format(account.get('name'), error))
        return False
    if nestingChanged(account['hierarchy'], usages):
        logger.warning('Device nesting changed in account "{}", but the device list still does not match the nesting '
                       'in the usage data, so Net Balances are skipped for this period'.format(account.get('name')))
        return False
    logger.info('Device nesting changed in account "{}"; the hierarchy was rebuilt'.format(account.get('name')))
    return True
