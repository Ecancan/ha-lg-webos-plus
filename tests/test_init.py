"""Setup, power and service tests."""

from unittest.mock import patch

from homeassistant.components.media_player import MediaPlayerEntityFeature
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_SUPPORTED_FEATURES
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.webostv_plus.const import CONF_MAC, DOMAIN

from .conftest import HOST, MAC, UUID


async def _setup(hass, entry):
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return er.async_get(hass)


async def test_setup_creates_entities(hass: HomeAssistant, client, entry) -> None:
    reg = await _setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    mp = reg.async_get_entity_id("media_player", DOMAIN, UUID)
    sw = reg.async_get_entity_id("switch", DOMAIN, f"{UUID}_power")
    assert mp and sw
    assert hass.states.get(sw).state == "on"
    feats = hass.states.get(mp).attributes[ATTR_SUPPORTED_FEATURES]
    assert feats & MediaPlayerEntityFeature.TURN_ON


async def test_setup_with_tv_off_connection_error(hass: HomeAssistant, client, entry) -> None:
    from aiowebostv.exceptions import WebOsTvConnectionError  # noqa: PLC0415

    client.connect.side_effect = WebOsTvConnectionError("CLOSE 1008")
    client.is_connected.return_value = False
    client.tv_state.is_on = False
    reg = await _setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(reg.async_get_entity_id("switch", DOMAIN, f"{UUID}_power")).state == "off"


async def test_mac_auto_detected_at_startup(hass: HomeAssistant, client) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN, unique_id=UUID, title="TV",
        data={"host": HOST, "client_secret": "k"},
    )
    await _setup(hass, entry)
    assert entry.options[CONF_MAC] == MAC


async def test_switch_turn_on_sends_wol(hass: HomeAssistant, client, entry) -> None:
    client.is_connected.return_value = False
    client.tv_state.is_on = False
    reg = await _setup(hass, entry)
    sw = reg.async_get_entity_id("switch", DOMAIN, f"{UUID}_power")
    with patch("custom_components.webostv_plus.wol._send") as send:
        await hass.services.async_call("switch", "turn_on", {"entity_id": sw}, blocking=True)
    packets, targets = send.call_args.args
    assert targets == ["192.168.71.255", HOST]
    assert packets[0][6:12] == bytes.fromhex(MAC.replace(":", ""))


async def test_media_player_turn_on_sends_wol(hass: HomeAssistant, client, entry) -> None:
    client.is_connected.return_value = False
    client.tv_state.is_on = False
    reg = await _setup(hass, entry)
    mp = reg.async_get_entity_id("media_player", DOMAIN, UUID)
    with patch("custom_components.webostv_plus.wol._send") as send:
        await hass.services.async_call("media_player", "turn_on", {"entity_id": mp}, blocking=True)
    assert send.called


async def test_switch_turn_off(hass: HomeAssistant, client, entry) -> None:
    reg = await _setup(hass, entry)
    sw = reg.async_get_entity_id("switch", DOMAIN, f"{UUID}_power")
    await hass.services.async_call("switch", "turn_off", {"entity_id": sw}, blocking=True)
    client.power_off.assert_awaited_once()


async def test_get_tv_details(hass: HomeAssistant, client, entry) -> None:
    reg = await _setup(hass, entry)
    mp = reg.async_get_entity_id("media_player", DOMAIN, UUID)
    resp = await hass.services.async_call(
        DOMAIN, "get_tv_details", {"entity_id": mp}, blocking=True, return_response=True
    )
    assert set(resp[mp]) == {"screen_state", "sound_output", "foreground_app", "picture", "inputs"}
