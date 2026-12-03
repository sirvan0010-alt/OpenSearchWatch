# Camera software supported by OpenSearchWatch

## Recommendation

For a new installation, use **Frigate** as the first supported camera/NVR integration.
Frigate is open source, runs locally, accepts RTSP camera streams and publishes
camera motion/health states over MQTT. OpenSearchWatch does not replace the NVR:
Frigate handles camera streams and its own recordings; OpenSearchWatch receives
only generic motion/device-health events.

- Frigate: https://frigate.video/ — recommended integration.
- Shinobi: https://shinobi.video/ — open-source alternative with a web UI, RTSP
  support and ONVIF discovery/manual camera setup. It is a good choice when the
  user primarily wants a traditional NVR interface. A direct Shinobi adapter is
  not implemented yet.
- ZoneMinder: https://zoneminder.com/ — mature open-source Linux CCTV/VMS
  alternative. A direct adapter is not implemented yet.
- Agent DVR: https://www.ispyconnect.com/ — supports ONVIF/RTSP and is easy to
  try on Windows, but it is not fully open source and some remote/mobile features
  require a paid plan. It is listed as an optional non-open-source alternative,
  not as a project dependency.

## Camera compatibility

The camera brand alone does not guarantee compatibility. The easiest route is:

1. Camera and NVR are on the same trusted local network as the Frigate host.
2. The camera exposes an RTSP stream (or an ONVIF profile from which Frigate can
   use the stream). Hikvision and Dahua commonly support RTSP; many generic
   ONVIF cameras do too.
3. Create a dedicated camera account with the minimum permissions needed.
4. Enter the RTSP URL in Frigate's local configuration. Do not put credentials
   in a public GitHub repository, screenshots, issue reports or chat messages.
5. Verify the stream in Frigate before enabling the OpenSearchWatch bridge.

If a camera is connected only to a proprietary NVR and does not expose a stream
to the local network, direct integration may not be possible. Some NVRs can
provide RTSP per channel; consult the exact NVR model and firmware.

## Simple Frigate -> OpenSearchWatch connection

This adapter intentionally consumes only these MQTT topics:

- `frigate/<camera_id>/motion`: only `ON` becomes a generic `motion` event.
- `frigate/<camera_id>/status/detect`: `online` / `offline` become generic
  device health events.

It does **not** subscribe to `frigate/events`, `frigate/reviews`,
`tracked_object_update`, snapshots, object counts, face recognition or LPR
topics. No image, clip, object label, person description, plate or identity is
forwarded. A motion event is not evidence that a wanted or missing person is
present.

### 1. Start the local OpenSearchWatch receiver

From the repository folder, in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m opensearchwatch.camera_events
```

Keep this terminal open. The receiver listens on loopback only:
`http://127.0.0.1:8765`.

### 2. Configure Frigate and MQTT

Install Frigate using its official installation guide:
https://docs.frigate.video/installation/

Configure Frigate to use a local MQTT broker (Mosquitto is a common open-source
choice). In Frigate's configuration, set the MQTT host to the broker's local
address and use the same credentials as the bridge. Add the camera's RTSP stream
using Frigate's camera configuration guide:
https://docs.frigate.video/configuration/cameras/

Example Dahua RTSP paths are documented by Frigate:
https://docs.frigate.video/configuration/camera_specific/

Hikvision and other vendors have model/firmware-specific RTSP paths. Do not
assume one URL works for every camera.

### 3. Start the OpenSearchWatch MQTT bridge

In a second PowerShell window:

```powershell
.\.venv\Scripts\Activate.ps1
$env:OSW_MQTT_HOST="127.0.0.1"
$env:OSW_MQTT_PORT="1883"
$env:OSW_MQTT_USERNAME="opensearchwatch"
$env:OSW_MQTT_PASSWORD="CHANGE_THIS_LOCAL_PASSWORD"
python -m opensearchwatch.frigate_mqtt
```

If MQTT runs on another machine, replace the host with its private LAN address.
Do not expose MQTT or the OpenSearchWatch receiver directly to the internet.
Use a broker account limited to read-only access to the two subscribed topic
patterns where the broker supports ACLs.

### 4. Verify

Trigger motion in front of a camera. The receiver log should show a generic
motion event with the camera ID. No footage or image should appear in the
OpenSearchWatch log or its notice index.

## Important limits

- Frigate is a separate application; OpenSearchWatch does not install or manage
  camera firmware, credentials, recording retention, PTZ or NVR storage.
- The MQTT adapter is a small integration, not a complete camera-management UI.
- Camera events are local technical signals only. They are never correlated with
  INTERPOL notices, and must never be treated as identification or grounds to
  confront or accuse anyone.
- Keep camera recordings under the owner's own lawful access and retention
  settings. Do not publish recordings or personal data to GitHub.
