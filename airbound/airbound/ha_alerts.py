"""Home Assistant's own alerts about its core, such as a security flaw fixed in a newer version.

AirBound makes Home Assistant reachable from the internet, so a Home Assistant
version with a known flaw is exposed through it. AirBound reads the list Home
Assistant publishes at alerts.home-assistant.io (the same list behind HA's own
Repairs) and warns on the status page while the running version is affected.
It warns and leaves remote access on: the person decides whether to turn it off.
"""

from __future__ import annotations

import logging
import re
import time

from aiohttp import ClientError, ClientSession, ClientTimeout

_LOGGER = logging.getLogger(__name__)

ALERTS_URL = "https://alerts.home-assistant.io/alerts.json"
CACHE = 3600  # alerts are rare; an hour is quick enough and keeps requests few
RETRY = 600  # after a failed fetch, ask again no sooner than this

_VERSION = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?(?:(a|b|rc|\.dev)(\d+))?")
_STAGES = {"a": 0, "b": 1, "rc": 2, ".dev": -1}

KEEP = 6 * 3600  # a list this old still counts while alerts.home-assistant.io can't be reached

_cache: dict = {"next": 0.0, "fetched": None, "alerts": []}  # fetched: when the list last came in, None if never


def parse_version(text: str) -> tuple | None:
    """A version as a comparable tuple; a pre-release sorts before its release. None if it isn't a version."""
    match = _VERSION.fullmatch((text or "").strip())
    if not match:
        return None
    major, minor, patch, stage, number = match.groups()
    pre = (_STAGES[stage], int(number)) if stage else (3, 0)
    return (int(major), int(minor), int(patch or 0), *pre)


def affecting_core(alerts: list, version: str) -> list[dict]:
    """The alerts about Home Assistant's core that apply to this version, the way HA's own alerts integration decides."""
    current = parse_version(version)
    if current is None:
        return []
    found = []
    for alert in alerts:
        if not isinstance(alert, dict):
            continue
        if not any(isinstance(i, dict) and i.get("package") == "homeassistant" for i in alert.get("integrations") or []):
            continue  # about one integration; Home Assistant shows those itself when the integration is in use
        rng = alert.get("homeassistant") or {}
        start = parse_version(rng.get("affected_from_version", ""))
        end = parse_version(rng.get("resolved_in_version", ""))
        if start and current < start:
            continue
        if end and current >= end:
            continue
        if not start and not end:
            continue  # no version range: nothing tells whether this version is affected
        found.append(alert)
    return found


async def core_alerts(session: ClientSession) -> list | None:
    """Home Assistant's alert list, cached; None when it couldn't be fetched."""
    now = time.monotonic()
    if now < _cache["next"]:
        return _known(now)
    try:
        async with session.get(ALERTS_URL, timeout=ClientTimeout(total=10)) as resp:
            resp.raise_for_status()
            alerts = await resp.json(content_type=None)
        if not isinstance(alerts, list):
            raise ValueError("not a list")
    except (ClientError, TimeoutError, ValueError) as err:
        _LOGGER.info("Couldn't read Home Assistant's alerts from %s: %s", ALERTS_URL, err)
        _cache["next"] = now + RETRY
        return _known(now)  # a short outage keeps the last list rather than hiding a warning
    _cache.update(next=now + CACHE, fetched=now, alerts=alerts)
    return alerts


def _known(now: float) -> list | None:
    fetched = _cache["fetched"]
    if fetched is None or now - fetched > KEEP:
        return None
    return _cache["alerts"]
