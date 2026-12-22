"""scripts/maintenance_report.py: Alpine findings a new image would fix are something to act on."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import maintenance_report  # noqa: E402


def test_alpine_findings_count_once_across_architectures():
    alerts = {
        "amd64-addon-airbound": {"high": 4, "medium": 6},
        "aarch64-addon-airbound": {"high": 3, "critical": 1, "low": 3},
        "crowdsec": {"high": 7},
    }
    assert maintenance_report.fixable_in_alpine(alerts) == 4


def test_only_minor_or_upstream_findings_need_no_new_image():
    assert maintenance_report.fixable_in_alpine({}) == 0
    assert maintenance_report.fixable_in_alpine({"amd64-addon-airbound": {"medium": 6}, "cscli": {"high": 7}}) == 0
