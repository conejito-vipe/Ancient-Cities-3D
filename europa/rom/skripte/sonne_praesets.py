"""Sun position for the three lighting presets of europa/rom/daten/rom_alles_komplett_v5.json.

Method: NOAA-style solar position (low precision, about 0.1 deg), stdlib only.
Location: Forum Romanum, 41.8925 N, 12.4853 E. Zone: Europe/Rome (CEST, UTC+2).
Azimuth is measured clockwise from north.
"""
import csv
import math
import os
from datetime import datetime, timedelta, timezone

LAT, LON = 41.8925, 12.4853
TZ = timezone(timedelta(hours=2))  # CEST

PRESETS = [
    # id, date (local), time (local), JSON elevation, JSON azimuth
    ("LIGHT_ROM_AFTERNOON", "2026-09-23", "15:00", 40.0, 230.0),
    ("LIGHT_ROM_GOLDEN_HOUR", "2026-08-15", "18:00", 13.0, 265.0),
    ("LIGHT_ROM_NOON_ZENITH", "2026-09-23", "12:30", 56.0, 180.0),
]


def solar(dt_local):
    dt = dt_local.astimezone(timezone.utc)
    jd = dt.timestamp() / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    mr = math.radians(m)
    c = (1.914602 - t * (0.004817 + 0.000014 * t)) * math.sin(mr) \
        + (0.019993 - 0.000101 * t) * math.sin(2 * mr) + 0.000289 * math.sin(3 * mr)
    true_long = l0 + c
    omega = 125.04 - 1934.136 * t
    app_long = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.degrees(math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(app_long))))
    y = math.tan(math.radians(eps / 2)) ** 2
    eot = 4 * math.degrees(
        y * math.sin(2 * math.radians(l0))
        - 2 * 0.016708634 * math.sin(mr)
        + 4 * 0.016708634 * y * math.sin(mr) * math.cos(2 * math.radians(l0))
        - 0.5 * y * y * math.sin(4 * math.radians(l0))
        - 1.25 * 0.016708634 ** 2 * math.sin(2 * mr))
    minutes_utc = dt.hour * 60 + dt.minute + dt.second / 60
    tst = (minutes_utc + eot + 4 * LON) % 1440
    ha = tst / 4 - 180
    lat_r, dec_r, ha_r = map(math.radians, (LAT, decl, ha))
    cos_zen = math.sin(lat_r) * math.sin(dec_r) + math.cos(lat_r) * math.cos(dec_r) * math.cos(ha_r)
    elev = 90 - math.degrees(math.acos(max(-1, min(1, cos_zen))))
    az = math.degrees(math.atan2(-math.sin(ha_r),
                                 math.tan(dec_r) * math.cos(lat_r) - math.sin(lat_r) * math.cos(ha_r))) % 360
    return elev, az


def main():
    out = os.path.join(os.path.dirname(__file__), "..", "daten", "licht_sonne_praesets.csv")
    rows = []
    for pid, day, hhmm, json_elev, json_az in PRESETS:
        dt = datetime.strptime(f"{day} {hhmm}", "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
        elev, az = solar(dt)
        rows.append({
            "preset": pid, "date_local": day, "time_local": hhmm, "zone": "Europe/Rome (CEST, UTC+2)",
            "elev_computed_deg": round(elev, 1), "azim_computed_deg": round(az, 1),
            "elev_json_deg": json_elev, "azim_json_deg": json_az,
            "method": "NOAA-style low precision, stdlib"})
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["preset"], r["elev_computed_deg"], r["azim_computed_deg"], "JSON:", r["elev_json_deg"], r["azim_json_deg"])


if __name__ == "__main__":
    main()
