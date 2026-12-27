#!/usr/bin/env python3
"""Fetch one observer ephemeris from NASA/JPL Horizons and publish its raw response."""
import argparse
import datetime as dt
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

TARGETS = {"10", "301", "199", "299", "499", "599", "699"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--target", default=os.getenv("TARGET", "301"))
    p.add_argument("--datetime-utc", default=os.getenv("DATETIME_UTC", ""))
    p.add_argument("--latitude", type=float, default=float(os.getenv("LATITUDE", "26.0")))
    p.add_argument("--longitude", type=float, default=float(os.getenv("LONGITUDE", "32.65")))
    p.add_argument("--elevation-m", type=float, default=float(os.getenv("ELEVATION_M", "0")))
    a = p.parse_args()

    if a.target not in TARGETS:
        raise SystemExit(f"Unsupported target ID: {a.target}")
    when = a.datetime_utc.strip()
    if not when:
        when = dt.datetime.now(dt.timezone.utc).replace(second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M")
    try:
        start = dt.datetime.strptime(when, "%Y-%m-%dT%H:%M").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        raise SystemExit("datetime-utc must use YYYY-MM-DDTHH:MM in UTC")
    stop = start + dt.timedelta(minutes=1)
    fmt = lambda value: value.strftime("%Y-%m-%d %H:%M:%S")
    params = {
        "format": "text", "COMMAND": f"'{a.target}'", "OBJ_DATA": "'NO'",
        "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'OBSERVER'", "CENTER": "'coord@399'",
        "COORD_TYPE": "'GEODETIC'",
        "SITE_COORD": f"'{a.longitude},{a.latitude},{a.elevation_m / 1000}'",
        "START_TIME": f"'{fmt(start)}'", "STOP_TIME": f"'{fmt(stop)}'",
        "STEP_SIZE": "'1m'", "QUANTITIES": "'1,4'", "ANG_FORMAT": "'DEG'",
        "CSV_FORMAT": "'YES'", "TIME_TYPE": "'UT'", "REF_SYSTEM": "'ICRF'",
        "APPARENT": "'AIRLESS'",
    }
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "ForgottenWisdom-SenetResearch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as response:
        body = response.read().decode("utf-8", errors="replace")
    if "$$SOE" not in body or "$$EOE" not in body:
        raise SystemExit("Horizons response did not contain a complete ephemeris table. Response begins:\n" + body[:1200])
    if "API ERROR" in body.upper():
        raise SystemExit("Horizons returned an API error:\n" + body[:1200])

    payload = {
        "schema_version": 1,
        "source": "NASA/JPL Horizons",
        "fetched_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "target_id": a.target,
        "target_name": {"10":"Sun","301":"Moon","199":"Mercury","299":"Venus","499":"Mars","599":"Jupiter","699":"Saturn"}[a.target],
        "datetime_utc": start.isoformat(timespec="minutes").replace("+00:00", "Z"),
        "observer": {"latitude_deg": a.latitude, "longitude_deg_east": a.longitude, "elevation_m": a.elevation_m},
        "request_url": url,
        "raw_response": body,
    }
    out = Path("senet/data/horizons-latest.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {payload['target_name']} ephemeris for {payload['datetime_utc']} to {out}")

if __name__ == "__main__":
    main()
