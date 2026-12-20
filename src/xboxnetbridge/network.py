"""Small, dependency-free network helpers."""

from __future__ import annotations

import json
import socket
import ssl
import urllib.request
from dataclasses import asdict, dataclass
from typing import Iterable


@dataclass
class NetworkProfile:
    mode: str = "dhcp"
    ip: str | None = None
    netmask: str | None = None
    gateway: str | None = None
    dns: list[str] | None = None

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2) + "\n"


def local_addresses() -> list[str]:
    addresses: set[str] = set()
    for family, _, _, _, sockaddr in socket.getaddrinfo(socket.gethostname(), None):
        if family == socket.AF_INET:
            addresses.add(sockaddr[0])
    return sorted(addresses)


def resolve(hostname: str) -> list[str]:
    return sorted({item[4][0] for item in socket.getaddrinfo(hostname, 80, socket.AF_INET)})


def https_check(url: str, timeout: float = 5.0) -> tuple[bool, str]:
    request = urllib.request.Request(url, headers={"User-Agent": "OpenXbox-NetBridge/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=ssl.create_default_context()) as response:
            return True, f"HTTP {response.status}"
    except Exception as exc:  # network diagnostics should report, not crash
        return False, f"{type(exc).__name__}: {exc}"


def validate_dns_servers(servers: Iterable[str]) -> list[tuple[str, bool, str]]:
    results = []
    for server in servers:
        try:
            socket.inet_aton(server)
            results.append((server, True, "valid IPv4 address"))
        except OSError:
            results.append((server, False, "not a valid IPv4 address"))
    return results

