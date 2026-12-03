# Architecture

## Components

1. **Official source collector** — queries the public INTERPOL Red and Yellow notice listing endpoints over HTTPS.
2. **Local minimal index** — stores opaque notice IDs, notice type, official source URL and retrieval time. It is local-only and gitignored.
3. **Official-source handoff** — the user opens the original INTERPOL notice page to review current information.
4. **Camera/NVR software** — Frigate is the first supported integration; it connects to RTSP camera streams and handles the NVR functions locally. Shinobi and ZoneMinder are documented alternatives without a direct adapter yet.
5. **Frigate MQTT bridge** — subscribes only to camera motion and detect-stream health topics, then forwards generic event metadata to the local receiver.
6. **Local camera event receiver** — accepts an allowlisted generic event type and pseudonymous device ID. It has no connection to the notice index and cannot perform identity matching.

## Trust boundaries

- INTERPOL is the source of the notice; this project is not.
- GitHub hosts code, not a central person database or camera footage.
- Camera/NVR networks and recordings remain under the home owner's control.
- MQTT should remain on the trusted local network and use a dedicated account with least-privilege ACLs.
- The bridge does not subscribe to Frigate object events, review events, snapshots, face recognition or LPR topics.
- No component correlates camera events with notice records.

## Data flow

```text
INTERPOL public listing API
        |
        v
local collector -----> local ignored JSON cache
        |
        v
official notice URL opened by a human

Hikvision / Dahua / ONVIF / RTSP camera
        |
        v
Frigate NVR -----> local recordings (kept in NVR)
        |
        | MQTT motion + detect health only
        v
OpenSearchWatch MQTT bridge
        |
        | event_type + pseudonymous device_id only
        v
local event receiver -----> local log only
(no image, no identity, no notice matching)
```

## Availability and correctness

The upstream API can change, block automated clients or return incomplete results. A failed refresh must never be interpreted as "no active notices". Preserve the last successful refresh timestamp and show stale/error status. Always verify an individual notice on the official source before acting.

A camera stream-health event describes Frigate's processing role, not necessarily the physical camera's complete health. Motion events can be false positives and are not evidence of a person's identity or conduct.
