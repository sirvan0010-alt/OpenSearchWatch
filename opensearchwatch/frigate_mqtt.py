"""Allowlisted Frigate MQTT -> local generic event bridge.

Only subscribes to camera motion state and detect-role health topics.
It never subscribes to Frigate object events, snapshots, face/LPR topics or
review events. Only generic event_type/device_id are forwarded locally.
"""
from __future__ import annotations

import logging
import os
import re
import requests
import paho.mqtt.client as mqtt

CAMERA_ID = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


def map_message(topic: str, payload: bytes, topic_prefix: str = "frigate") -> dict | None:
    """Map only approved Frigate topics to generic camera events."""
    parts = topic.split("/")
    if len(parts) == 3 and parts[0] == topic_prefix and parts[2] == "motion":
        camera = parts[1]
        state = payload.decode("utf-8", errors="ignore").strip().upper()
        if CAMERA_ID.fullmatch(camera) and state == "ON":
            return {"event_type": "motion", "device_id": camera}
        return None

    if (len(parts) == 4 and parts[0] == topic_prefix
            and parts[2] == "status" and parts[3] == "detect"):
        camera = parts[1]
        state = payload.decode("utf-8", errors="ignore").strip().lower()
        if not CAMERA_ID.fullmatch(camera):
            return None
        if state == "offline":
            return {"event_type": "device_offline", "device_id": camera}
        if state == "online":
            return {"event_type": "device_online", "device_id": camera}
    return None


def main() -> None:
    host = os.getenv("OSW_MQTT_HOST", "127.0.0.1")
    port = int(os.getenv("OSW_MQTT_PORT", "1883"))
    prefix = os.getenv("OSW_MQTT_PREFIX", "frigate").strip("/")
    username = os.getenv("OSW_MQTT_USERNAME")
    password = os.getenv("OSW_MQTT_PASSWORD")
    receiver = os.getenv("OSW_EVENT_RECEIVER", "http://127.0.0.1:8765/event")

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="opensearchwatch-bridge")
    if username:
        client.username_pw_set(username, password)
    
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            client.subscribe([(f"{prefix}/+/motion", 0),
                              (f"{prefix}/+/status/detect", 0)])
            logging.info("Connected to MQTT; subscribed only to motion and detect-health topics")
        else:
            logging.error("MQTT connection failed: %s", reason_code)

    def on_message(client, userdata, msg):
        event = map_message(msg.topic, msg.payload, prefix)
        if event is None:
            return
        try:
            response = requests.post(receiver, json=event, timeout=3)
            response.raise_for_status()
            logging.info("Forwarded generic camera event: %s", event["event_type"])
        except requests.RequestException as exc:
            logging.warning("Local event receiver unavailable: %s", exc)

    client.on_connect = on_connect
    client.on_message = on_message
    logging.info("Connecting to MQTT broker %s:%s", host, port)
    client.connect(host, port, keepalive=30)
    client.loop_forever()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
