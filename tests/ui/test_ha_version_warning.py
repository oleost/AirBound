"""The warning about a Home Assistant version with a known flaw, on the status page in a real browser."""

import json
import sys
from pathlib import Path

from test_users_step import playwright, server, steps  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_ha_alerts import ALERTS  # noqa: E402

from airbound.checks import check_ha_version  # noqa: E402


def test_status_page_shows_the_warning_with_a_link(server):  # noqa: F811
    warning = check_ha_version("2026.12.1", ALERTS).as_dict()

    def handle(route):
        path = route.request.url.split("/api/", 1)[1]
        if path == "state":
            body = {
                "settings": {"mode": "hosted", "live": True, "url": "https://x.airbound.dev"},
                "steps": steps(True),
                "complete": True,
                "landing": "overview",
            }
        elif path == "status":
            body = {"checks": [warning], "refused_logins": 0}
        elif path == "bans":
            body = {"bans": []}
        elif path == "clients":
            body = {"enabled": False, "official": [], "allowed": [], "blocked": []}
        else:
            body = {}
        route.fulfill(status=200, content_type="application/json", body=json.dumps(body))

    with playwright.sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.route("**/api/**", handle)
        page.goto(server + "#overview")
        page.get_by_role("heading", name="Remote access needs attention").wait_for()
        assert page.get_by_text("Home Assistant has issued a warning about version 2026.12.1", exact=False).is_visible()
        link = page.get_by_role("link", name="Read Home Assistant's warning")
        assert link.get_attribute("href") == "https://alerts.home-assistant.io/alerts/orjson/"
        assert link.get_attribute("target") == "_blank" and link.get_attribute("rel") == "noopener"
        page.get_by_role("button", name="Turn off remote access").click()  # the way out the text points to
        page.get_by_role("heading", name="Turn off remote access for now").wait_for(timeout=5000)
        browser.close()
