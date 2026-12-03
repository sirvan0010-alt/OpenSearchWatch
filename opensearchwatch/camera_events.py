"""Minimal local-only generic camera event receiver.

This module accepts device/motion event metadata only. It does not accept images,
video, face data, identity labels, notice IDs or free-form person descriptions.
"""
from __future__ import annotations

from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import logging

ALLOWED_TYPES = {"motion", "line_crossing", "tamper", "device_offline", "device_online"}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/event":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 1 <= length <= 2048:
                self.send_error(413)
                return
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict) or set(body) != {"event_type", "device_id"}:
                self.send_error(400, "Only event_type and device_id fields are accepted")
                return
            event_type = body.get("event_type")
            device_id = body.get("device_id")
            if event_type not in ALLOWED_TYPES or not isinstance(device_id, str) or not 1 <= len(device_id) <= 64:
                self.send_error(400, "Only generic event_type and device_id are accepted")
                return
            record = {
                "received_at": datetime.now(timezone.utc).isoformat(),
                "event_type": event_type,
                "device_id": device_id,
                "note": "Generic device event only; no person identity inferred.",
            }
            logging.info("%s", json.dumps(record))
            self.send_response(202)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"accepted":true,"identity_matching":false}')
        except (ValueError, json.JSONDecodeError):
            self.send_error(400, "Invalid JSON")
    
    def log_message(self, fmt, *args):
        logging.info("camera-event-receiver: " + fmt, *args)


def main():
    # Loopback only by default; do not expose this service to the public internet.
    server = HTTPServer(("127.0.0.1", 8765), Handler)
    logging.info("Listening on http://127.0.0.1:8765 (loopback only)")
    server.serve_forever()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
