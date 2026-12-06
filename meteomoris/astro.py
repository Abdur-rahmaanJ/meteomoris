"""
Offline astronomy helpers for Mauritius.

Pure functions: no network, no cache, no class state. Based on the
abridged series from Jean Meeus, "Astronomical Algorithms" (ch. 47/48).
Accuracy: illumination within about 1 percentage point, which is
plenty for display and for solunar-style scoring.
"""
import datetime
import math

# Mauritius has no daylight saving time, so a fixed offset is correct.
MAURITIUS_UTC_OFFSET_HOURS = 4
MAURITIUS_TZ = datetime.timezone(datetime.timedelta(hours=MAURITIUS_UTC_OFFSET_HOURS))

_UNIX_EPOCH_JD = 2440587.5
_J2000_JD = 2451545.0
_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)

# Eight 45-degree bands centred on 0, 45, ..., 315 degrees of elongation.
# Names for the four main phases match the keys of Meteo.get_moonphase().
_PHASE_NAMES = [
    "new moon",
    "waxing crescent",
    "first quarter",
    "waxing gibbous",
    "full moon",
    "waning gibbous",
    "last quarter",
    "waning crescent",
]


def _julian_day(dt):
    """Julian day (UT) of a datetime. Naive datetimes are Mauritius time."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=MAURITIUS_TZ)
    return _UNIX_EPOCH_JD + (dt - _EPOCH).total_seconds() / 86400.0


def _elongation(dt):
    """Geocentric elongation of the moon from the sun, in degrees [0, 360)."""
    t = (_julian_day(dt) - _J2000_JD) / 36525.0

    d = (297.8501921 + 445267.1114034 * t - 0.0018819 * t ** 2
         + t ** 3 / 545868.0 - t ** 4 / 113065000.0)
    m = 357.5291092 + 35999.0502909 * t - 0.0001536 * t ** 2 + t ** 3 / 24490000.0
    mp = (134.9633964 + 477198.8675055 * t + 0.0087414 * t ** 2
          + t ** 3 / 69699.0 - t ** 4 / 14712000.0)

    d, m, mp = (math.radians(x % 360.0) for x in (d, m, mp))

    psi = (math.degrees(d)
           + 6.289 * math.sin(mp)
           - 2.100 * math.sin(m)
           + 1.274 * math.sin(2 * d - mp)
           + 0.658 * math.sin(2 * d)
           + 0.214 * math.sin(2 * mp)
           + 0.110 * math.sin(d))
    return psi % 360.0


def moon_illumination(dt=None):
    """
    Moon state at a moment in time.

    dt: datetime (aware, or naive meaning Mauritius time). Defaults to now.

    return
        {'illumination': 53.2, 'phase': 'waxing gibbous', 'waxing': True}

    'illumination' is the lit percentage of the disc (0-100).
    'phase' is the 45-degree band the moon is in, so e.g. 'full moon'
    lasts about 3.7 days, unlike the exact instants from get_moonphase().
    """
    if dt is None:
        dt = datetime.datetime.now(MAURITIUS_TZ)

    psi = _elongation(dt)
    illumination = (1 - math.cos(math.radians(psi))) / 2 * 100
    band = int(((psi + 22.5) % 360) // 45)

    return {
        "illumination": round(illumination, 1),
        "phase": _PHASE_NAMES[band],
        "waxing": psi < 180,
    }