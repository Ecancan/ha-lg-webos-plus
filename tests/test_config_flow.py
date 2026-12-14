"""Config and options flow tests."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.webostv_plus.const import CONF_BROADCAST_ADDRESS, CONF_MAC, DOMAIN

from .conftest import HOST, MAC


async def test_user_flow_detects_mac(hass: HomeAssistant, client) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"host": HOST})
    assert result["step_id"] == "pairing"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {CONF_MAC: MAC}


async def test_options_flow_validates_mac(hass: HomeAssistant, client, entry) -> None:
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_MAC: "not-a-mac"}
    )
    assert result["errors"] == {CONF_MAC: "invalid_mac"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_MAC: "11-22-33-44-55-66", CONF_BROADCAST_ADDRESS: ""}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_MAC] == "11:22:33:44:55:66"
    assert entry.options[CONF_BROADCAST_ADDRESS] == "255.255.255.255"
