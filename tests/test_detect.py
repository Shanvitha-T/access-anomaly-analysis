import pandas as pd
import pytest

import detect


@pytest.fixture(scope="module")
def findings():
    return detect.run("data", "output_test")


@pytest.fixture(scope="module")
def planted():
    return pd.read_csv("data/planted_patterns.csv")


def ids(df, pattern):
    return set(df.loc[df["pattern"] == pattern, "employee_id"])


def test_every_planted_pattern_is_found(findings, planted):
    for pattern in ["privilege_creep", "sod_conflict", "access_outlier"]:
        assert ids(planted, pattern) <= ids(findings, pattern), pattern


def test_creep_and_outliers_have_no_false_positives(findings, planted):
    assert ids(findings, "privilege_creep") == ids(planted, "privilege_creep")
    assert ids(findings, "access_outlier") == ids(planted, "access_outlier")


def test_extra_sod_conflicts_are_real_conflicts(findings, planted):
    """Anyone flagged beyond the planted ten must be a privilege-creep person who holds both Admin roles."""
    extra = ids(findings, "sod_conflict") - ids(planted, "sod_conflict")
    assert extra <= ids(planted, "privilege_creep")

    accounts = pd.read_csv("data/accounts_extended.csv")
    admin = accounts[(accounts["role"] == "Admin") & (accounts["status"] == "Active")]
    for emp in extra:
        apps = set(admin.loc[admin["employee_id"] == emp, "app_id"])
        assert {"APP01", "APP02"} <= apps


def test_nobody_is_listed_for_two_conflicting_reasons(findings):
    outliers = ids(findings, "access_outlier")
    creep = ids(findings, "privilege_creep")
    assert not (outliers & creep)


def test_findings_have_severity_and_detail(findings):
    assert set(findings["severity"]) <= {"High", "Medium"}
    assert findings["detail"].notna().all()
    assert (findings.loc[findings["pattern"] == "access_outlier", "severity"] == "Medium").all()


def test_detection_is_repeatable(tmp_path):
    first = detect.run("data", tmp_path / "one")
    second = detect.run("data", tmp_path / "two")
    pd.testing.assert_frame_equal(first, second)

def test_charts_are_created(tmp_path):
    import charts

    names = charts.run("data", tmp_path)
    assert names == [
        "accounts_distribution.png",
        "findings_by_department.png",
        "findings_by_pattern.png",
    ]
    assert all((tmp_path / n).stat().st_size > 5000 for n in names)

def test_outlier_threshold_sensitivity(monkeypatch, planted):
    """A looser threshold never flags fewer people, and the planted outliers survive at 2.5."""
    employees, accounts = detect.load("data")
    profile = detect.employee_profile(employees, accounts)

    counts = {}
    for z in [2.5, 3.0, 3.5]:
        monkeypatch.setattr(detect, "OUTLIER_Z", z)
        counts[z] = set(detect.find_access_outliers(profile)["employee_id"])

    assert len(counts[2.5]) >= len(counts[3.0]) >= len(counts[3.5])
    assert ids(planted, "access_outlier") <= counts[2.5]
    assert len(counts[3.0]) == 6