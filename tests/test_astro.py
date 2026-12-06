import datetime

import pytest

from meteomoris.astro import MAURITIUS_TZ, moon_illumination

UTC = datetime.timezone.utc


def utc(*args):
    return datetime.datetime(*args, tzinfo=UTC)


# (moment, expected illumination %, tolerance, expected phase)
# Reference instants are published new/full/quarter times (UTC);
# cross-check them against get_moonphase() if you doubt them.
KNOWN = [
    (utc(2025, 12, 4, 23, 14), 100, 1.0, "full moon"),
    (utc(2025, 12, 20, 1, 43), 0, 1.0, "new moon"),
    (utc(2025, 12, 11, 20, 51), 50, 2.0, "last quarter"),
    (utc(2025, 12, 27, 19, 9), 50, 2.0, "first quarter"),
    (utc(2024, 4, 8, 18, 21), 0, 1.0, "new moon"),
    (utc(2025, 3, 14, 6, 55), 100, 1.0, "full moon"),
]


@pytest.mark.parametrize("moment,expected,tol,phase", KNOWN)
def test_known_phases(moment, expected, tol, phase):
    result = moon_illumination(moment)
    assert abs(result["illumination"] - expected) <= tol
    assert result["phase"] == phase


def test_waxing_flag():
    assert moon_illumination(utc(2025, 12, 24))["waxing"] is True
    assert moon_illumination(utc(2025, 12, 8))["waxing"] is False


def test_naive_datetime_is_mauritius_time():
    aware = datetime.datetime(2025, 12, 24, 12, 0, tzinfo=MAURITIUS_TZ)
    naive = datetime.datetime(2025, 12, 24, 12, 0)
    assert moon_illumination(naive) == moon_illumination(aware)


def test_default_is_now():
    result = moon_illumination()
    assert 0 <= result["illumination"] <= 100
    assert set(result) == {"illumination", "phase", "waxing"}