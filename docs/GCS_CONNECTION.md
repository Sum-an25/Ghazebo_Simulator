# GCS Connection

This repository is designed to support ground control stations through MAVLink UDP.

## QGroundControl

Default local endpoint:

```text
udp:127.0.0.1:14550
```

QGroundControl typically listens for MAVLink UDP traffic on port `14550`. The simulator stack should route SITL MAVLink output to this endpoint.

## SITL With GCS Forwarding

Use the Ubuntu launcher when you want ArduPilot SITL to send MAVLink output directly to QGroundControl:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh --frame quad --qgc-ip 127.0.0.1
```

For a remote QGroundControl machine, replace the IP:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh --frame hexa --qgc-ip 192.168.1.25 --qgc-port 14550
```

Supported frames:

- `quad`
- `hexa`
- `octa`
- `y6`

The launcher also supports `--wipe`:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh --frame quad --qgc-ip 127.0.0.1 --wipe
```

QGroundControl and Herelink can be used at the same time:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh \
  --frame quad \
  --qgc-ip 127.0.0.1 \
  --herelink-ip 192.168.1.50
```

## Troubleshooting

- Firewall: allow inbound and outbound MAVLink UDP traffic on the configured port.
- Wrong IP: confirm the QGroundControl device IP before starting SITL.
- Different Wi-Fi subnet: make sure the simulator host and GCS are on reachable networks.
- Wrong UDP port: confirm the listening port, usually `14550`.
- QGC already connected to another vehicle: disconnect stale links before testing.

## Future Routing

The final implementation may also use:

- MAVProxy.
- mavlink-router.
- A backend-managed MAVLink bridge.

## Known Limitations

- Add tested QGroundControl setup screenshots or command examples.
- Add backend-managed routing controls.
