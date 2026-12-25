"""Gets every January hour from 2016 to 2026 at five spots along I-71: air temperature, wind and snowfall.

Run: python3 work/power-engineer/fetch_weather.py       Needs a network. About 20 seconds.
Source: Open-Meteo historical weather service, which serves the European weather center's ERA5 record of past weather.
        https://open-meteo.com/en/docs/historical-weather-api
Writes: data/weather_jan.csv   year, day, hour (Eastern time), spot, i71_mile, temp_c, wind_ms (at 10 m up), wind_from_deg, gust_ms, snow_cm
"""
import csv
import json
import os
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "weather_jan.csv")
# I-71 mile marker, name, latitude, longitude (taken from data/i71_mileposts.csv)
SPOTS = [(10, "Cincinnati", 39.174033, -84.398722), (65, "Jeffersonville", None, None), (110, "Columbus", None, None),
         (174, "Mansfield", None, None), (235, "Medina-Cleveland", None, None)]
posts = {float(r["mile"]): r for r in csv.DictReader(open(os.path.join(HERE, "data", "i71_mileposts.csv")))}
SPOTS = [(m, n, float(posts[float(m)]["lat"]), float(posts[float(m)]["lon"])) for m, n, _, _ in SPOTS]

rows = []
for year in range(2016, 2027):
    q = {"latitude": ",".join(f"{s[2]:.4f}" for s in SPOTS), "longitude": ",".join(f"{s[3]:.4f}" for s in SPOTS),
         "start_date": f"{year}-01-01", "end_date": f"{year}-01-31",
         "hourly": "temperature_2m,wind_speed_10m,wind_direction_10m,wind_gusts_10m,snowfall",
         "wind_speed_unit": "ms", "timezone": "America/New_York"}
    url = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(q)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                d = json.load(r)
            break
        except Exception as err:
            print("  retry", year, str(err)[:80])
            time.sleep(5 + 10 * attempt)
    else:
        raise SystemExit(f"no weather for {year}")
    d = d if isinstance(d, list) else [d]
    for (mile, name, _, _), loc in zip(SPOTS, d):
        h = loc["hourly"]
        for i, t in enumerate(h["time"]):
            if h["temperature_2m"][i] is None:
                continue
            rows.append([year, int(t[8:10]), int(t[11:13]), name, mile, h["temperature_2m"][i], h["wind_speed_10m"][i],
                         h["wind_direction_10m"][i], h["wind_gusts_10m"][i], h["snowfall"][i]])
    print(year, "ok,", len(rows), "rows so far")
    time.sleep(1)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["year", "day", "hour", "spot", "i71_mile", "temp_c", "wind_ms", "wind_from_deg", "gust_ms", "snow_cm"])
    w.writerows(rows)
print("wrote", len(rows), "rows to", OUT)
