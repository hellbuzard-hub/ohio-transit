"""The road, the weather and the physics of one car. Used by place_strips.py and power_sim.py.

Nothing to run here. Miles are I-71 mile markers: 0 at the Ohio River in Cincinnati, 248 in Cleveland.
Every input sits in P below with its unit and a source, or the word guess.
"""
import csv
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MI, LB, G = 1609.344, 0.45359237, 9.81

P = {
    # the car
    "box_full_lb": 67200,       # spec/numbers.json. Every loaded box is taken as full: harder than real life
    "box_empty_lb": 8800,       # spec/numbers.json
    "car_lb": 38000,            # car/weigh.py today, with locks, bigger battery and pickup. The goal is 38,000: a lighter car only helps
    "cruise_mph": 45.0,         # spec/numbers.json
    "catch_mph": 50.0,          # sim/swarm.c
    "motor_wheel_kw": 224.0,    # what climbing 3% at 30 mph takes (work/auditor/start.md). Today's four 55 hp motors hold 164
    "drive_eff": 0.90,          # spec/numbers.json engine_to_wheel: electric power to wheel rim, and back when braking
    "rolling": 0.002,           # spec/numbers.json
    "cold_rolling_per_c": 0.01, # guess: 1% more rolling drag for each degree C below 10 (stiff grease)
    "curves": 0.0002,           # guess: extra drag of gentle highway curves, as a share of weight
    "cda_m2": 8.0,              # spec/numbers.json, one car alone
    "yaw_per_deg": 0.03,        # guess: 3% more drag area for each degree the wind comes from the side, up to 15 degrees
    "wind_at_car": 0.80,        # guess: wind at box height as a share of wind 10 m up
    "onboard_kw": 5.0,          # spec/numbers.json
    "winter_kw": 2.0,           # guess: heaters for battery, sensors, brakes and the pickup shoe
    # the battery and the pickup
    "battery_kwh": 60.0, "battery_kw": 250.0,   # my choice, tested here
    "one_way_eff": 0.95,        # spec/check.py uses .95 each way
    "converter_eff": 0.97,      # guess: 1,500 to 800 volt converter on the car
    "full": 0.95, "taper_from": 0.85,  # guess: full charging power up to 85%, falling to nothing at 95%
    "start": 0.60,              # my rule: no car comes onto I-71 under 60%. Ports top it up; on lines without strips its engine does
    "engine_starts_at": 0.10,   # my rule: the engine would start at 10%. The test passes only if that never happens
    "slow_below": 0.35, "slow_until": 0.50, "slow_mph": 35.0,  # my rule: a car under 35% drops to 35 mph until it is back to 50%
    "no_catch_below": 0.50,     # my rule: a car under half does not run at 50 mph to catch the string ahead
}

HUBS = {'Cincinnati': 0.5, 'Jeffersonville': 40.5, 'Columbus South': 79.8, 'Columbus North': 114.6, 'Mansfield': 168.6, 'Cleveland': 226.5}  # placed so the legs are the 62, 38, 16, 55 and 72 miles of sim/swarm.c


def rows(name):
    path = os.path.join(HERE, "data", name)
    if not os.path.exists(path):                                          # the weather is the same file as the old route's, so it is kept there only
        path = os.path.join(HERE, "..", "power_route", "data", name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Road:
    """Height, slope and heading every tenth of a mile, from profile.py (USGS heights)."""

    def __init__(self):
        r = rows("i71_grade.csv")
        self.mile, self.lon, self.lat, self.height, self.grade, self.heading = (
            np.array([float(x[k]) for x in r]) for k in ("mile", "lon", "lat", "height_m", "grade_pct", "heading_deg"))
        self.grade = self.grade / 100

    def cell(self, mile):
        return np.clip((np.asarray(mile) * 10).astype(int), 0, len(self.mile) - 1)

    def point(self, mile):
        return float(np.interp(mile, self.mile, self.lon)), float(np.interp(mile, self.mile, self.lat))


class Weather:
    """Hour by hour weather at five spots for eleven Januaries (Open-Meteo archive, fetch_weather.py)."""

    def __init__(self):
        self.days = {}
        for r in rows("weather_jan.csv"):
            d = self.days.setdefault((int(r["year"]), int(r["day"])), {})
            d[(float(r["i71_mile"]), int(r["hour"]))] = (float(r["temp_c"]), float(r["wind_ms"]), float(r["wind_from_deg"]))
        self.spots = sorted({m for m, _ in next(iter(self.days.values()))})

    def grid(self, day, road):
        """temp C, wind toward east, wind toward north: arrays [hour 0-24][road cell]."""
        d = self.days[day]
        t, e, n = (np.zeros((25, len(road.mile)), np.float32) for _ in range(3))
        for h in range(25):
            w = [d[(m, min(h, 23))] for m in self.spots]
            rad = [math.radians(x[2]) for x in w]
            t[h] = np.interp(road.mile, self.spots, [x[0] for x in w])
            e[h] = np.interp(road.mile, self.spots, [-x[1] * math.sin(a) for x, a in zip(w, rad)])
            n[h] = np.interp(road.mile, self.spots, [-x[1] * math.cos(a) for x, a in zip(w, rad)])
        return t, e, n


def air_density(height_m, temp_c):
    return 101325 * (1 - 2.2558e-5 * height_m) ** 5.2559 / (287.05 * (temp_c + 273.15))


def push(v, kg, grade, drag, head, cross, rho, temp_c, p=P):
    """Newtons at the wheel rims to hold v (m/s). head and cross are the wind along and across the track, m/s at car height."""
    roll = p["rolling"] * (1 + p["cold_rolling_per_c"] * np.clip(10 - temp_c, 0, None)) + p["curves"]
    along = v + head
    speed = np.sqrt(along * along + cross * cross)
    yaw = np.degrees(np.arctan2(np.abs(cross), np.maximum(along, 0.1)))
    area = p["cda_m2"] * drag * (1 + p["yaw_per_deg"] * np.minimum(yaw, 15))
    return kg * G * (roll + grade) + 0.5 * rho * area * speed * along


def speed_and_power(kg, grade, drag, head, cross, rho, temp_c, want_ms, p=P):
    """Speed the motors can hold, and electric power on the car's 800 V side, kW. Below zero means braking gives power back."""
    cap = p["motor_wheel_kw"] * 1000
    v = np.array(np.broadcast_to(want_ms, np.shape(grade)), float)
    for _ in range(6):                                   # settles to the speed where push x speed = the motors' limit
        f = push(v, kg, grade, drag, head, cross, rho, temp_c, p)
        over = f * v > cap
        if not np.any(over):
            break
        v = np.where(over, 0.5 * (v + np.maximum(cap / np.maximum(f, 1), 3.0)), v)
    f = push(v, kg, grade, drag, head, cross, rho, temp_c, p)
    wheel = np.minimum(f * v, cap) / 1000
    dc = np.where(wheel > 0, wheel / p["drive_eff"], np.maximum(wheel, -cap / 1000) * p["drive_eff"])
    return v, dc + p["onboard_kw"] + p["winter_kw"]


def charge_limit(level, p=P):
    """How many kW the battery will take at this level (share of full)."""
    return p["battery_kw"] * np.clip((p["full"] - level) / (p["full"] - p["taper_from"]), 0, 1)


def wind_on_track(road, cells, east, north, going_north, p=P):
    """Head wind and side wind for a car, m/s at car height."""
    a = np.radians(road.heading[cells])
    s = np.where(going_north, 1.0, -1.0)
    along = (east * np.sin(a) + north * np.cos(a)) * s     # wind blowing the way the car goes
    across = east * np.cos(a) - north * np.sin(a)
    return -along * p["wind_at_car"], across * p["wind_at_car"]


def day_name(day):
    return f"January {day[1]}, {day[0]}"
