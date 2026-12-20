from __future__ import annotations

import argparse
import json
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__
from .network import NetworkProfile, https_check, local_addresses, resolve, validate_dns_servers


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - stdlib API name
        if self.path not in ("/", "/health"):
            self.send_error(404, "not found")
            return
        body = json.dumps({"ok": True, "service": "openxbox-netbridge", "version": __version__}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def cmd_doctor(_: argparse.Namespace) -> int:
    print("OpenXbox NetBridge network doctor")
    print("Local IPv4 addresses:", ", ".join(local_addresses()) or "none found")
    try:
        gateway = socket.gethostbyname(socket.getfqdn())
        print("Hostname resolves to:", gateway)
    except OSError as exc:
        print("Hostname resolution: FAILED -", exc)
    try:
        print("DNS test (example.com):", ", ".join(resolve("example.com")))
    except OSError as exc:
        print("DNS test: FAILED -", exc)
    ok, detail = https_check("https://example.com")
    print("HTTPS test:", "PASS -" if ok else "FAILED -", detail)
    return 0 if ok else 1


def cmd_profile(args: argparse.Namespace) -> int:
    if args.dhcp:
        profile = NetworkProfile(mode="dhcp")
    else:
        missing = [name for name in ("ip", "netmask", "gateway") if not getattr(args, name)]
        if missing:
            raise SystemExit("static mode requires: " + ", ".join(missing))
        dns = args.dns or []
        invalid = [item for item, valid, _ in validate_dns_servers(dns) if not valid]
        if invalid:
            raise SystemExit("invalid DNS IPv4 address(es): " + ", ".join(invalid))
        profile = NetworkProfile("static", args.ip, args.netmask, args.gateway, dns)
    output = Path(args.output)
    output.write_text(profile.to_json(), encoding="utf-8")
    print(f"Wrote {profile.mode} Xbox profile to {output}")
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    server = ThreadingHTTPServer((args.host, args.port), HealthHandler)
    print(f"Health endpoint listening at http://{args.host}:{args.port}/health")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping")
    finally:
        server.server_close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="xbox-netbridge")
    sub = parser.add_subparsers(dest="command", required=True)
    doctor = sub.add_parser("doctor", help="check local DNS and HTTPS reachability")
    doctor.set_defaults(func=cmd_doctor)
    profile = sub.add_parser("profile", help="write a dashboard-ready network profile")
    mode = profile.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dhcp", action="store_true")
    mode.add_argument("--static", action="store_true")
    profile.add_argument("--ip")
    profile.add_argument("--netmask")
    profile.add_argument("--gateway")
    profile.add_argument("--dns", nargs="*")
    profile.add_argument("--output", default="xbox-network.json")
    profile.set_defaults(func=cmd_profile)
    serve = sub.add_parser("serve", help="serve a LAN health endpoint")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    serve.set_defaults(func=cmd_serve)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)

