"""Fetch minimal INTERPOL notice identifiers into a local-only cache.

No notice detail records, photographs, names or biometric data are fetched.
"""
from __future__ import annotations

import argparse
import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

BASE = "https://ws-public.interpol.int/notices/v1"
ALLOWED_HOST = "ws-public.interpol.int"
KINDS = ("red", "yellow")
USER_AGENT = "OpenSearchWatch/0.1 (+https://github.com/sirvan0010-alt/OpenSearchWatch)"
NOTICE_ID_RE = re.compile(r"^[0-9]{4}-[0-9]+$")


def _notice_id(href: str, kind: str) -> str | None:
    parsed = urlparse(href)
    if parsed.scheme != "https" or parsed.hostname != ALLOWED_HOST:
        return None
    match = re.fullmatch(rf"/notices/v1/{kind}/([0-9]{{4}}-[0-9]+)", parsed.path)
    if not match:
        return None
    candidate = match.group(1)
    return candidate if NOTICE_ID_RE.fullmatch(candidate) else None


def fetch_kind(session: requests.Session, kind: str, max_pages: int = 100) -> list[dict[str, str]]:
    if kind not in KINDS:
        raise ValueError("Unsupported notice category")
    url = f"{BASE}/{kind}"
    found: dict[str, dict[str, str]] = {}
    for _ in range(max_pages):
        response = session.get(
            url,
            params={"page": 1, "resultPerPage": 160} if url.endswith(f"/{kind}") else None,
            timeout=(5, 20),
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        response.raise_for_status()
        payload = response.json()
        notices = payload.get("_embedded", {}).get("notices", [])
        for href in notices:
            if not isinstance(href, str):
                continue
            notice_id = _notice_id(href, kind)
            if notice_id:
                found[notice_id] = {
                    "type": kind,
                    "notice_id": notice_id,
                    "source_url": f"https://www.interpol.int/en/How-we-work/Notices/View-{kind.title()}-Notices",
                }
        next_href = payload.get("_links", {}).get("next", {}).get("href")
        if not next_href:
            break
        parsed = urlparse(next_href)
        if (
            parsed.scheme != "https"
            or parsed.hostname != ALLOWED_HOST
            or not (parsed.path == f"/notices/v1/{kind}" or parsed.path.startswith(f"/notices/v1/{kind}/"))
        ):
            raise ValueError("Upstream pagination link failed host/path validation")
        url = next_href
    else:
        raise ValueError(f"Reached max_pages={max_pages} for {kind}; refusing an incomplete refresh")
    return list(found.values())


def collect(output: Path, max_pages: int = 100) -> dict:
    session = requests.Session()
    records = []
    errors = {}
    for kind in KINDS:
        try:
            records.extend(fetch_kind(session, kind, max_pages=max_pages))
        except (requests.RequestException, ValueError, json.JSONDecodeError) as exc:
            errors[kind] = str(exc)
            logging.error("Could not refresh %s notices: %s", kind, exc)
    if errors:
        # Never replace a previously good cache with an empty or partial result.
        raise RuntimeError(f"Refresh incomplete; existing cache was left untouched: {errors}")
    now = datetime.now(timezone.utc).isoformat()
    result = {
        "schema_version": 1,
        "retrieved_at": now,
        "complete": not errors,
        "errors": errors,
        "notice_count": len(records),
        "notices": sorted(records, key=lambda item: (item["type"], item["notice_id"])),
        "warning": "Local cache only. Verify every notice on the official INTERPOL website. Not an identity or guilt determination.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_text(json.dumps(result, indent=2), encoding="utf-8")
    temporary.replace(output)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/notices-index.json"))
    parser.add_argument("--max-pages", type=int, default=100)
    args = parser.parse_args()
    if not 1 <= args.max_pages <= 1000:
        parser.error("--max-pages must be between 1 and 1000")
    result = collect(args.output, args.max_pages)
    print(f"Saved {result['notice_count']} notice identifiers to {args.output}")
    print(f"Refresh complete: {result['complete']}")
    if result["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    main()
