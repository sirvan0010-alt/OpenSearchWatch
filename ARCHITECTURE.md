# Architecture

## Components

1. **Official source collector** — queries the public INTERPOL Red and Yellow notice listing endpoints over HTTPS.
2. **Local minimal index** — stores opaque notice IDs, notice type, official source URL and retrieval time. It is local-only and gitignored.
3. **Official-source handoff** — the user opens the original INTERPOL notice page to review current information.
4. **Optional local camera event receiver** — accepts generic motion/device events only. It has no connection to the notice index and cannot perform identity matching.

## Trust boundaries

- INTERPOL is the source of the notice; this project is not.
- GitHub hosts code, not a central person database or camera footage.
- Camera/NVR networks remain under the home owner's control.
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

Hikvision / ONVIF generic event
        |
        v
local event receiver -----> local log only
(no image, no identity, no notice matching)
```

## Availability and correctness

The upstream API can change, block automated clients or return incomplete results. A failed refresh must never be interpreted as "no active notices". Preserve the last successful refresh timestamp and show stale/error status. Always verify an individual notice on the official source before acting.
