"""Home Assistant's alerts about its core: which versions they cover, and the warning on the status page."""

import asyncio

import pytest
from aiohttp import ClientError

from airbound import ha_alerts
from airbound.checks import check_ha_version

# Shaped like https://alerts.home-assistant.io/alerts.json on 11 December 2026.
ORJSON = {
    "id": "orjson",
    "title": "Update Home Assistant Core to address orjson vulnerabilities",
    "integrations": [{"package": "homeassistant"}],
    "homeassistant": {"package": "homeassistant", "resolved_in_version": "2026.12.2", "max": "2026.12.2"},
    "alert_url": "https://alerts.home-assistant.io/alerts/orjson/",
}
FITBIT = {  # about one integration, not the core
    "id": "fitbit",
    "title": "Legacy Fitbit Web API has been shut down",
    "integrations": [{"package": "fitbit"}],
    "homeassistant": {"package": "homeassistant", "resolved_in_version": "2026.12.0", "max": "2026.12.0"},
    "alert_url": "https://alerts.home-assistant.io/alerts/fitbit/",
}
RANGE = {
    "id": "range",
    "title": "A flaw from 2026.10 until 2026.11.3",
    "integrations": [{"package": "homeassistant"}],
    "homeassistant": {"affected_from_version": "2026.10.0", "resolved_in_version": "2026.11.3"},
}
ALERTS = [ORJSON, FITBIT, RANGE]


def test_versions_compare_like_home_assistant():
    v = ha_alerts.parse_version
    assert v("2026.12.1") < v("2026.12.2") < v("2026.12.10")
    assert v("2026.12.2b0") < v("2026.12.2")
    assert v("2026.12.0.dev20261201") < v("2026.12.0b1") < v("2026.12.0rc1") < v("2026.12.0")
    assert v("0.110") == v("0.110.0")
    assert v("landingpage") is None and v("") is None


def test_only_core_alerts_for_the_running_version():
    assert ha_alerts.affecting_core(ALERTS, "2026.12.1") == [ORJSON]
    assert ha_alerts.affecting_core(ALERTS, "2026.12.2b1") == [ORJSON]
    assert ha_alerts.affecting_core(ALERTS, "2026.12.2") == []
    assert ha_alerts.affecting_core(ALERTS, "2026.10.5") == [ORJSON, RANGE]
    assert ha_alerts.affecting_core(ALERTS, "2026.9.0") == [ORJSON]


def test_unknown_version_or_odd_entries_warn_about_nothing():
    assert ha_alerts.affecting_core(ALERTS, "landingpage") == []
    no_range = {"id": "x", "integrations": [{"package": "homeassistant"}]}
    assert ha_alerts.affecting_core([no_range, "junk", {"integrations": "junk"}], "2026.12.1") == []


def test_warning_names_the_flaw_the_fix_and_links_to_it():
    check = check_ha_version("2026.12.1", ALERTS)
    assert not check.ok and check.id == "ha_version"
    assert "version 2026.12.1" in check.detail and "orjson" in check.detail
    assert "Update Home Assistant to 2026.12.2 or newer" in check.detail
    assert "turn off remote access" in check.detail
    assert check.fix_step == "off"  # the page with the switch, for those who can't update yet
    assert check.link_url == "https://alerts.home-assistant.io/alerts/orjson/"


def test_several_alerts_ask_for_the_newest_fix():
    assert "to 2026.12.2 or newer" in check_ha_version("2026.10.5", ALERTS).detail


def test_no_warning_when_up_to_date():
    assert check_ha_version("2026.12.2", ALERTS) is None


def test_link_only_to_home_assistants_alert_site():
    elsewhere = {**ORJSON, "alert_url": "https://example.com/phish"}
    check = check_ha_version("2026.12.1", [elsewhere])
    assert check.link_url is None and check.link_label is None


class FakeResponse:
    def __init__(self, body):
        self._body = body

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def raise_for_status(self):
        if isinstance(self._body, Exception):
            raise self._body

    async def json(self, content_type=None):
        return self._body


class FakeSession:
    def __init__(self, *bodies):
        self.bodies = list(bodies)
        self.calls = 0

    def get(self, url, timeout=None):
        assert url == ha_alerts.ALERTS_URL
        self.calls += 1
        return FakeResponse(self.bodies.pop(0))


@pytest.fixture
def clock(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(ha_alerts.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(ha_alerts, "_cache", {"next": 0.0, "fetched": None, "alerts": []})
    return now


def test_list_is_cached_for_an_hour(clock):
    session = FakeSession(ALERTS, [])
    assert asyncio.run(ha_alerts.core_alerts(session)) == ALERTS
    clock[0] += ha_alerts.CACHE - 1
    assert asyncio.run(ha_alerts.core_alerts(session)) == ALERTS and session.calls == 1
    clock[0] += 2
    assert asyncio.run(ha_alerts.core_alerts(session)) == [] and session.calls == 2


def test_outage_keeps_the_last_list_and_waits_before_retrying(clock):
    session = FakeSession(ALERTS, ClientError("down"), ALERTS)
    asyncio.run(ha_alerts.core_alerts(session))
    clock[0] += ha_alerts.CACHE
    assert asyncio.run(ha_alerts.core_alerts(session)) == ALERTS  # failed fetch, last list still counts
    clock[0] += ha_alerts.RETRY - 1
    assert asyncio.run(ha_alerts.core_alerts(session)) == ALERTS and session.calls == 2
    clock[0] += 1
    asyncio.run(ha_alerts.core_alerts(session))
    assert session.calls == 3


def test_never_fetched_or_too_old_means_no_verdict(clock):
    assert asyncio.run(ha_alerts.core_alerts(FakeSession(ClientError("down")))) is None
    session = FakeSession(ALERTS, *[ClientError("down")] * 10)
    clock[0] += ha_alerts.RETRY
    asyncio.run(ha_alerts.core_alerts(session))
    clock[0] += ha_alerts.KEEP + 1
    assert asyncio.run(ha_alerts.core_alerts(session)) is None


def test_a_body_that_is_not_a_list_is_refused(clock):
    assert asyncio.run(ha_alerts.core_alerts(FakeSession({"error": "x"}))) is None


def test_fixed_by_updating_home_assistant_not_in_airbound():
    assert check_ha_version("2026.12.1", ALERTS).fixed_outside
