# Herelink Connection

Herelink GCS support will use MAVLink UDP over Wi-Fi.

## Expected Network Model

- The Ubuntu simulator host and Herelink controller must be on the same reachable Wi-Fi network.
- The simulator host sends or routes MAVLink UDP packets to the Herelink IP and port.
- Firewall rules must allow outbound and inbound MAVLink UDP traffic.

## Configuration

Set the Herelink endpoint in `.env`:

```bash
MAVLINK_HERELINK_OUT=udp:192.168.0.10:14550
```

Replace `192.168.0.10` with the actual Herelink IP address.

## SITL With Herelink Forwarding

Use the Ubuntu launcher to send ArduPilot SITL MAVLink output directly to the Herelink controller:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh --frame quad --herelink-ip 192.168.0.10
```

Use a custom UDP port if required:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh --frame quad --herelink-ip 192.168.0.10 --herelink-port 14550
```

QGroundControl and Herelink can receive MAVLink at the same time:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh \
  --frame quad \
  --qgc-ip 127.0.0.1 \
  --herelink-ip 192.168.0.10
```

Add `--wipe` when you need to reset SITL state:

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh --frame quad --herelink-ip 192.168.0.10 --wipe
```

## Connection Checklist

1. Connect PC and Herelink to same Wi-Fi.
2. Find Herelink IP.
3. Run script with `--herelink-ip`.
4. Open QGC/Solex on Herelink.
5. Confirm heartbeat.

## Troubleshooting

- Firewall: allow inbound and outbound MAVLink UDP traffic on the configured port.
- Wrong IP: confirm the Herelink IP from the controller network settings.
- Different Wi-Fi subnet: keep the simulator PC and Herelink on the same reachable network.
- Wrong UDP port: confirm the app on Herelink is listening on the configured port, usually `14550`.
- QGC already connected to another vehicle: disconnect existing links before testing SITL.

## Known Limitations

- Add field test checklist.
