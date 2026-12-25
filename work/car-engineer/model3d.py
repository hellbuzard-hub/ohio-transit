"""Writes model3d.json, the car for the 3D web page: python3 work/car-engineer/model3d.py     (plain Python 3)

Inches; x across, y along, z up from the top of the rail; "at" is the middle of a shape. The shapes are the same ones the weight, fit and
strength sums use (car.py). Turns follow the right-hand rule. The pickup arms are drawn out and the track brakes up. The lock is left out, its pocket is empty.
"""
import json
import os

import car

HERE = os.path.dirname(os.path.abspath(__file__))


def rounded(v):
    return round(v, 2) if isinstance(v, float) else [rounded(x) for x in v] if isinstance(v, (list, tuple)) else v


def build():
    parts = [{k: rounded(v) for k, v in s.items()} for s in [q for p in car.PARTS for q in p["shapes"]] + car.box_shapes()]
    moves = [
        {"what": "right pickup arm folds up", "group": "pickup-front-right", "slide": [0, 0, 0], "turn": {"axis": "y", "about": [48, 168, 9.4], "degrees": -90}, "start_s": 0, "end_s": 2},
        {"what": "left pickup arm folds up", "group": "pickup-rear-left", "slide": [0, 0, 0], "turn": {"axis": "y", "about": [-48, -168, 9.4], "degrees": 90}, "start_s": 0, "end_s": 2},
        {"what": "track brakes drop onto the rail", "group": "track-brakes", "slide": [0, 0, -car.PAN], "turn": {"axis": "x", "about": [0, 0, 0], "degrees": 0}, "start_s": 3, "end_s": 3.7},
        {"what": "box lifts clear of the car", "group": "box", "slide": [0, 0, 3.5], "turn": {"axis": "x", "about": [0, 0, 0], "degrees": 0}, "start_s": 6, "end_s": 8},
        {"what": "box slides to the port", "group": "box", "slide": [130, 0, 0], "turn": {"axis": "x", "about": [0, 0, 0], "degrees": 0}, "start_s": 8, "end_s": 14}]
    labels = [{"text": s["name"], "at": rounded([s["at"][0], s["at"][1], s["at"][2] + 8])} for s in parts if s["name"].startswith("Servo motor")]
    labels += [{"text": t, "at": a} for t, a in (("Diesel engine, 142 hp", [0, 21, 42]), ("Generator", [0, -5, 33]), ("Battery, 60 kWh", [0, -89, 32]), ("Fuel tank, 50 gal", [0, -33, 25]),
               ("Radiator", [0, 56, 43]), ("Motor drives", [0, 78, 41]), ("Pickup shoe", [62, 168, 14]), ("Magnetic track brake", [30, 109, 14]), ("Spring-applied brake", [10, 180, 26]),
               ("Two-stage springs", [40, 168, 28]), ("Room for the lock", [0, 235, 35]), ("Side beam", [48, 60, 40]), ("Box corner lock", [44, 236, 49]))]
    names = {s["group"] for s in parts}
    assert all(m["group"] in names for m in moves) and len(parts) < 250
    json.dump({"units": "in", "parts": parts, "moves": moves, "labels": labels}, open(os.path.join(HERE, "model3d.json"), "w"), separators=(",", ":"))
    motors = sorted({s["group"] for s in parts if s["name"].startswith("Servo motor")})
    print(f"wrote model3d.json: {len(parts)} parts, {len(names)} groups, {len(moves)} moves, {len(labels)} labels, {os.path.getsize(os.path.join(HERE, 'model3d.json')) / 1000:.0f} KB; servo motor groups: {', '.join(motors)}")


if __name__ == "__main__":
    build()
