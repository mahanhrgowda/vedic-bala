from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import Any

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
NAISARGIKA = {
    "Sun": 60.0, "Moon": 51.43, "Venus": 42.86, "Jupiter": 34.29,
    "Mercury": 25.71, "Mars": 17.14, "Saturn": 8.57,
}
MINIMUM_RUPAS = {
    "Sun": 6.5, "Moon": 6.0, "Mars": 5.0, "Mercury": 7.0,
    "Jupiter": 6.5, "Venus": 5.5, "Saturn": 5.0,
}
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

def _julian_day_utc(dt_utc: datetime) -> float:
    try:
        import swisseph as swe
    except ImportError as exc:
        raise RuntimeError("pyswisseph is required. Install requirements.txt.") from exc
    hour = dt_utc.hour + dt_utc.minute / 60 + dt_utc.second / 3600 + dt_utc.microsecond / 3.6e9
    return swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, hour)

def _to_sidereal_sign(longitude: float) -> tuple[str, float]:
    longitude %= 360.0
    idx = int(longitude // 30)
    return SIGNS[idx], longitude % 30.0

def calculate_ephemeris(birth: dict[str, Any]) -> dict[str, Any]:
    import swisseph as swe
    local = datetime.fromisoformat(f"{birth['date']}T{birth['time']}")
    tz = timezone(timedelta(hours=float(birth["timezone_hours"])))
    utc = local.replace(tzinfo=tz).astimezone(timezone.utc)
    jd = _julian_day_utc(utc)

    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
    ids = {
        "Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS,
        "Mercury": swe.MERCURY, "Jupiter": swe.JUPITER,
        "Venus": swe.VENUS, "Saturn": swe.SATURN,
        "Rahu (mean)": swe.MEAN_NODE,
    }
    positions = []
    raw = {}
    for name, pid in ids.items():
        xx, ret = swe.calc_ut(jd, pid, flags)
        lon = float(xx[0]) % 360.0
        sign, deg = _to_sidereal_sign(lon)
        speed = float(xx[3])
        positions.append({
            "Planet": name, "Longitude (°)": round(lon, 8),
            "Sign": sign, "Degree in sign (°)": round(deg, 8),
            "Daily speed (°)": round(speed, 8),
            "Motion": "Retrograde" if speed < 0 else "Direct",
        })
        raw[name] = lon

    raw["Ketu"] = (raw["Rahu (mean)"] + 180.0) % 360.0
    sign, deg = _to_sidereal_sign(raw["Ketu"])
    positions.append({
        "Planet": "Ketu", "Longitude (°)": round(raw["Ketu"], 8),
        "Sign": sign, "Degree in sign (°)": round(deg, 8),
        "Daily speed (°)": None, "Motion": "Opposite mean node",
    })

    # Whole-sign ascendant is derived from Swiss Ephemeris sidereal houses.
    cusps, ascmc = swe.houses_ex(jd, float(birth["latitude"]),
                                 float(birth["longitude"]), b'W',
                                 swe.FLG_SIDEREAL)
    asc = float(ascmc[0]) % 360
    asc_sign, asc_deg = _to_sidereal_sign(asc)
    mc = float(ascmc[1]) % 360
    mc_sign, mc_deg = _to_sidereal_sign(mc)

    return {
        "julian_day_ut": jd,
        "utc_datetime": utc.isoformat(),
        "ayanamsa_degrees": float(swe.get_ayanamsa_ut(jd)),
        "ascendant": {"longitude": asc, "sign": asc_sign, "degree": asc_deg},
        "midheaven": {"longitude": mc, "sign": mc_sign, "degree": mc_deg},
        "positions": positions,
    }

def build_audit(birth: dict[str, Any]) -> dict[str, Any]:
    eph = calculate_ephemeris(birth)
    pos = eph["positions"]
    bhava_rows = []
    for n in range(1, 13):
        sign = SIGNS[(SIGNS.index(eph["ascendant"]["sign"]) + n - 1) % 12]
        bhava_rows.append({
            "House": n, "Whole-sign": sign,
            "Lord": ["Mars","Venus","Mercury","Moon","Sun","Mercury",
                     "Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"][SIGNS.index(sign)],
            "Bhāva Bala (virūpas)": None,
            "Status": "Not calculated — validated Bhāva Bala engine required",
        })

    components = []
    for planet in PLANETS:
        components.append({
            "Planet": planet,
            "Sthāna Bala": None, "Dig Bala": None, "Kāla Bala": None,
            "Cheṣṭā Bala": None, "Naisargika Bala": NAISARGIKA[planet],
            "Dṛk Bala": None, "Total Ṣaḍbala": None,
            "Minimum (rūpas)": MINIMUM_RUPAS[planet],
            "Status": "Only Naisargika Bala established; other components require validated engine",
        })

    nais = [{"Planet": p, "Naisargika Bala (virūpas)": NAISARGIKA[p],
             "Naisargika Bala (rūpas)": round(NAISARGIKA[p]/60, 4)}
            for p in PLANETS]

    notes = [
        "Planetary longitudes and angles are calculated with Swiss Ephemeris using Lahiri sidereal settings.",
        "The app does not claim that a full Parāśari Ṣaḍbala or Bhāva Bala implementation has run.",
        "Only the classical fixed Naisargika Bala values are presented as established Bala scores.",
        "No total Ṣaḍbala, numerical Bhāva Bala, or Iṣṭa/Kāṣṭa score is fabricated.",
        "Whole-sign house labels are shown for chart context; they are not a substitute for Sripati Bhāva Bala.",
        "For a complete result, connect and validate a version-specific PyJHora adapter and record its exact version and conventions.",
    ]
    return {
        "birth_chart": {**birth, "UTC": eph["utc_datetime"],
                        "Julian Day UT": eph["julian_day_ut"],
                        "Lahiri ayanamsa (degrees)": eph["ayanamsa_degrees"],
                        "Ascendant": eph["ascendant"],
                        "Midheaven": eph["midheaven"]},
        "planetary_positions": pos,
        "naisargika_bala": nais,
        "shadbala_components": components,
        "bhava_bala": bhava_rows,
        "ishta_kashta": [{"Planet": p, "Iṣṭa Phala": None, "Kāṣṭa Phala": None,
                          "Status": "Pending validated Uchcha and Cheṣṭā Bala"} for p in PLANETS],
        "status": {"astronomy": "Calculated", "shadbala": "Incomplete",
                   "bhava_bala": "Incomplete"},
        "notes": notes,
    }
