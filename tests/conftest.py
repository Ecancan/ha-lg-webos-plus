"""Fixtures for LG webOS TV Plus tests."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.webostv_plus.const import CONF_BROADCAST_ADDRESS, CONF_MAC, DOMAIN

HOST = "192.168.1.50"
UUID = "some-uuid"
MAC = "7c:01:3e:49:b1:ae"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations."""
    return


def _client(is_on: bool = True) -> MagicMock:
    client = MagicMock()
    client.connect = AsyncMock()
    client.disconnect = AsyncMock()
    client.power_off = AsyncMock()
    client.client_key = "client-key"
    client.is_connected = MagicMock(return_value=is_on)
    client.is_registered = MagicMock(return_value=True)
    client.register_state_update_callback = AsyncMock()
    client.tv_info.hello = {"deviceUUID": UUID}
    client.tv_info.system = {"modelName": "OLED77B65LA"}
    client.tv_info.software = {"major_ver": "1", "minor_ver": "2"}
    client.tv_state.is_on = is_on
    client.tv_state.is_screen_on = is_on
    client.tv_state.media_state = []
    client.tv_state.sound_output = "tv_speaker"
    client.tv_state.apps = {}
    client.tv_state.inputs = {}
    client.tv_state.current_app_id = None
    client.tv_state.volume = 10
    client.tv_state.muted = False
    client.tv_state.channels = []
    client.tv_state.current_channel = None
    client.request = AsyncMock(
        return_value={
            "wiredInfo": {"macAddress": "7C:01:3E:49:B1:AE"},
            "wifiInfo": {"macAddress": ""},
        }
    )
    return client


@pytest.fixture
def client():
    """Patch WebOsClient everywhere it is created."""
    c = _client()
    with (
        patch("custom_components.webostv_plus.WebOsClient", return_value=c),
        patch("custom_components.webostv_plus.config_flow.WebOsClient", return_value=c),
    ):
        yield c


@pytest.fixture
def entry() -> MockConfigEntry:
    """A configured entry with MAC options."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="LG webOS TV OLED77B65LA",
        unique_id=UUID,
        data={"host": HOST, "client_secret": "client-key"},
        options={CONF_MAC: MAC, CONF_BROADCAST_ADDRESS: "192.168.71.255"},
    )
