# Camera and NVR event integration

## Scope

The local receiver accepts only generic events:
- motion;
- line crossing;
- camera tamper;
- device online/offline.

It does not request or accept snapshots, video, audio, face crops, license plates, identity labels, notice identifiers or descriptions of people. It is not connected to the public-notice collector.

For the easiest supported camera integration, use Frigate and the OpenSearchWatch MQTT bridge. See [CAMERA_SOFTWARE.md](CAMERA_SOFTWARE.md) and [FRIGATE_SETUP.md](FRIGATE_SETUP.md).

## Local receiver

Install dependencies and run:

```powershell
python -m pip install -r requirements.txt
python -m opensearchwatch.camera_events
```

The service listens only on `127.0.0.1:8765`. Example event:

```json
{"event_type":"motion","device_id":"front-gate"}
```

`POST http://127.0.0.1:8765/event`

Do not expose the receiver to the public internet. If adapting another NVR event bridge, configure it to send only the allowlisted event type and a pseudonymous device ID. Keep NVR recordings under the owner's existing local retention controls.

## Frigate MQTT bridge

Install dependencies, start the receiver, then in another terminal run:

```powershell
python -m opensearchwatch.frigate_mqtt
```

Configure `OSW_MQTT_HOST`, `OSW_MQTT_PORT`, `OSW_MQTT_USERNAME` and `OSW_MQTT_PASSWORD` as environment variables for your local MQTT broker. See the complete instructions in [CAMERA_SOFTWARE.md](CAMERA_SOFTWARE.md).

The bridge subscribes only to:
- `frigate/+/motion` — only `ON` is forwarded as generic motion.
- `frigate/+/status/detect` — online/offline stream-processing status.

It intentionally does not subscribe to Frigate's tracked-object, event, review, snapshot, face, plate or object-count topics.

## Human response

A motion event is not a notice match and does not imply wrongdoing. The event receiver merely confirms that a device emitted an event. Do not use it to follow, confront, identify or publicly accuse anyone.
