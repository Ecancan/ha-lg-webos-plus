"""Wake-on-LAN helper tests."""

import pytest

from custom_components.webostv_plus.wol import magic_packet, normalize_mac, parse_macs


def test_normalize_and_parse():
    assert normalize_mac("7C-01-3E-49-B1-AE") == "7c:01:3e:49:b1:ae"
    assert parse_macs("7c013e49b1ae, 11:22:33:44:55:66") == [
        "7c:01:3e:49:b1:ae",
        "11:22:33:44:55:66",
    ]
    assert parse_macs("") == []
    with pytest.raises(ValueError):
        normalize_mac("zz:01")


def test_magic_packet():
    pkt = magic_packet("7c:01:3e:49:b1:ae")
    assert len(pkt) == 102
    assert pkt[:6] == b"\xff" * 6
    assert pkt[6:12] == bytes.fromhex("7c013e49b1ae")
