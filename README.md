# OpenXbox NetBridge

OpenXbox NetBridge is an open-source companion tool for bringing a modded original Xbox back onto modern home networks and internet services.

The first release is deliberately small and safe:

- diagnoses the PC's LAN, gateway, DNS, and outbound HTTPS path;
- generates an Xbox dashboard network profile with DHCP or static settings;
- provides a local HTTP health endpoint for testing from the Xbox;
- documents the path toward an optional legacy-TLS compatibility relay.

> This project does not recreate Xbox Live, bypass service authentication, or include Microsoft code or keys. It is intended for owner-operated consoles, homebrew, and community services.

## Quick start

Requires Python 3.10 or newer.

```powershell
python -m xboxnetbridge doctor
python -m xboxnetbridge profile --dhcp --output xbox-network.json
python -m xboxnetbridge serve --host 0.0.0.0 --port 8080
```

Open `http://<pc-ip>:8080/health` from the Xbox or another device on the same LAN. The profile file is a portable hand-off for a dashboard or installer; it does not write to the console by itself.

For a static profile:

```powershell
python -m xboxnetbridge profile --ip 192.168.1.50 --netmask 255.255.255.0 --gateway 192.168.1.1 --dns 1.1.1.1 8.8.8.8
```

## Project status

The diagnostic/profile/health-server core is usable today. A future console-side component can use the same profile format and health endpoint while a host-side relay handles modern TLS for selected community endpoints. The relay is intentionally not enabled yet; a transparent internet relay would need careful certificate, authentication, privacy, and abuse controls.

## Development

```powershell
python -m unittest discover -s tests -v
python -m xboxnetbridge --help
```

Contributions are welcome. Please use the issue tracker for hardware-specific dashboard behavior and adapter testing.

## License

MIT. See [LICENSE](LICENSE).

