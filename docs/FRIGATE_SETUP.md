# Frigate quick setup

This guide is a short path for a home user with an IP camera. Follow Frigate's
official installation guide for the full, current requirements:
https://docs.frigate.video/installation/

1. Install Docker Engine / Docker Desktop on a supported host.
2. Install Frigate using the official Compose example:
   https://docs.frigate.video/installation/
3. Install a local Mosquitto MQTT broker and create a dedicated username/password.
4. Configure Frigate's `mqtt:` section with that broker's private LAN address.
5. Add one camera with its RTSP main/sub stream. Start with one camera and verify
   the live stream before adding more.
6. Start OpenSearchWatch's local event receiver and MQTT bridge as described in
   [CAMERA_SOFTWARE.md](CAMERA_SOFTWARE.md).

## Camera stream examples

Dahua-compatible RTSP paths often look like:

```text
rtsp://CAMERA_USER:CAMERA_PASSWORD@CAMERA_IP:554/cam/realmonitor?channel=1&subtype=0
```

Use the camera vendor's documentation for the exact path. Do not paste a real
password into this example, a public issue or a committed configuration file.

For Hikvision, use the RTSP path documented for the exact model and stream.
Many models use a path pattern like:

```text
rtsp://CAMERA_USER:CAMERA_PASSWORD@CAMERA_IP:554/Streaming/Channels/101
```

This is a common pattern, not a guarantee for every model/NVR/firmware.

## Privacy-safe integration behavior

The OpenSearchWatch bridge subscribes only to Frigate motion state and detect
stream health. It deliberately ignores object events and all snapshot, face,
license-plate and review topics. Do not broaden the subscription without a
separate privacy and security review.
