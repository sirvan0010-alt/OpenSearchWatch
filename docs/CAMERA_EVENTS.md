# Camera and NVR event integration

## Scope

The initial adapter is intentionally limited to generic events:
- motion;
- line crossing;
- camera tamper;
- device online/offline.

It does not request or accept snapshots, video, audio, face crops, license plates, identity labels, notice identifiers or descriptions of people. It is not connected to the public-notice collector.

## Local receiver

Install dependencies and run:

```bash
python -m opensearchwatch.camera_events
```

The service listens only on `127.0.0.1:8765`. Example event:

```json
{"event_type":"motion","device_id":"front-gate"}
```

`POST http://127.0.0.1:8765/event`

Do not expose the receiver to the public internet. If adapting a Hikvision or ONVIF event bridge, configure it to send only the allowlisted event type and a pseudonymous device ID. Keep NVR recordings under the owner's existing local retention controls.

## Human response

A motion event is not a notice match and does not imply wrongdoing. The event receiver merely confirms that a device emitted an event. Do not use it to follow, confront, identify or publicly accuse anyone.
