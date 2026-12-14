"""Wake-on-LAN helpers for LG webOS TV Plus."""

from __future__ import annotations

import asyncio
import re
import socket

from .const import WOL_PORT, WOL_REPEAT

_MAC_RE = re.compile(r"^[0-9a-f]{12}$")


def normalize_mac(value: str) -> str:
    """Return MAC as aa:bb:cc:dd:ee:ff or raise ValueError."""
    raw = re.sub(r"[^0-9a-fA-F]", "", value or "").lower()
    if not _MAC_RE.match(raw):
        raise ValueError(f"Invalid MAC address: {value!r}")
    return ":".join(raw[i : i + 2] for i in range(0, 12, 2))


def parse_macs(value: str | None) -> list[str]:
    """Parse a comma/space separated MAC list (wired + Wi-Fi)."""
    if not value:
        return []
    return [normalize_mac(part) for part in re.split(r"[,\s;]+", value) if part]


def magic_packet(mac: str) -> bytes:
    """Build a Wake-on-LAN magic packet."""
    return b"\xff" * 6 + bytes.fromhex(normalize_mac(mac).replace(":", "")) * 16


def _send(packets: list[bytes], targets: list[str]) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for _ in range(WOL_REPEAT):
            for target in targets:
                for packet in packets:
                    try:
                        sock.sendto(packet, (target, WOL_PORT))
                    except OSError:
                        # A single unreachable target must not block the others.
                        continue


async def async_send_wol(
    macs: list[str], broadcast_address: str, host: str | None = None
) -> None:
    """Send magic packets to the broadcast address (and the TV IP as fallback)."""
    targets = [broadcast_address]
    if host and host not in targets:
        targets.append(host)
    packets = [magic_packet(mac) for mac in macs]
    await asyncio.get_running_loop().run_in_executor(None, _send, packets, targets)
