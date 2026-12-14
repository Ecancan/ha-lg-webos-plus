"""Constants for the LG webOS TV Plus integration."""

import asyncio

import aiohttp
from aiowebostv import WebOsTvCommandError

try:
    from aiowebostv.exceptions import WebOsTvConnectionError
except ImportError:  # older aiowebostv
    WebOsTvConnectionError = WebOsTvCommandError

from homeassistant.const import Platform

DOMAIN = "webostv_plus"
PLATFORMS = [Platform.MEDIA_PLAYER, Platform.SWITCH]
DATA_HASS_CONFIG = "hass_config"
DEFAULT_NAME = "LG webOS TV"

ATTR_BUTTON = "button"
ATTR_PAYLOAD = "payload"
ATTR_SOUND_OUTPUT = "sound_output"

CONF_ON_ACTION = "turn_on_action"
CONF_SOURCES = "sources"
CONF_MAC = "mac"
CONF_BROADCAST_ADDRESS = "broadcast_address"
DEFAULT_BROADCAST_ADDRESS = "255.255.255.255"
WOL_PORT = 9
WOL_REPEAT = 3

SERVICE_BUTTON = "button"
SERVICE_COMMAND = "command"
SERVICE_SELECT_SOUND_OUTPUT = "select_sound_output"
SERVICE_GET_TV_DETAILS = "get_tv_details"

LIVE_TV_APP_ID = "com.webos.app.livetv"

WEBOSTV_EXCEPTIONS = (
    ConnectionResetError,
    WebOsTvCommandError,
    WebOsTvConnectionError,
    aiohttp.ClientConnectorError,
    aiohttp.ServerDisconnectedError,
    aiohttp.WSMessageTypeError,
    asyncio.CancelledError,
    asyncio.TimeoutError,
)
