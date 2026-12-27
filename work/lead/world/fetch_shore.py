"""The real Lake Erie shore at Perry, for the 3D picture of the four reactors: land cover, heights, roads, streams and buildings round a made-up base line that runs along the shore, 1 km inland.
There is no track there; the line only tells build_world.py where the land lies. Run: python3 work/lead/world/fetch_shore.py       then: python3 work/lead/world/build_world.py shore, and build_world.py index
Sources, public, read only: the same map servers as fetch_cover.py, fetch_heights.py and work/route-own/fetch_map.py. Half a minute."""
import json, math, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "..", "route-own")); import fetch_map as F, fetch_cover as C, build_world as BW
OUT = os.path.join(H, "data", "shore"); os.makedirs(OUT, exist_ok=True); PLANT = (-81.1433, 41.8008)                                            # where Perry's reactors stand today
def cover(x0, y0, x1, y1):
    kx, ky = 111.32 * math.cos(math.radians((y0 + y1) / 2)), 110.95; nx, ny = int(round((x1 - x0) * kx / .05)), int(round((y1 - y0) * ky / .05)); u = f"https://www.mrlc.gov/geoserver/mrlc_display/wms?service=WMS&version=1.1.1&request=GetMap&layers=NLCD_2021_Land_Cover_L48&styles=&srs=EPSG:4326&bbox={x0:.5f},{y0:.5f},{x1:.5f},{y1:.5f}&width={nx}&height={ny}&format=image/png"
    rgb = C.png(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=60).read()); key = rgb.astype(int) @ [65536, 256, 1]; cls = np.zeros(key.shape, np.uint8)
    for v in np.unique(key):
        c = (int(v) >> 16, int(v) >> 8 & 255, int(v) & 255); m = C.CLASS.get(c)
        if m is None: m = 0 if c == (255, 255, 255) else C.CLASS[min(C.CLASS, key=lambda p: sum((a - b) ** 2 for a, b in zip(p, c)))]
        cls[key == v] = m
    return cls, np.array([x0, y0, x1, y1])
def main():
    t0 = time.time(); box = (-81.24, 41.73, -81.03, 41.88); a, b = cover(*box); np.savez_compressed(os.path.join(H, "data", "cover_shore.npz"), a0=a, b0=b); ny, nx = a.shape
    # the shore: in every column of the map, the lowest cell from which only water lies to the north
    lon = box[0] + (np.arange(nx) + .5) * (box[2] - box[0]) / nx; edge = []
    for i in range(nx):
        w = np.isin(a[:, i], (11, 0)); k = 0
        while k < ny and w[k]: k += 1
        edge.append(box[3] - k * (box[3] - box[1]) / ny)
    e, n = BW.tm(lon, np.array(edge)); pe, pn = (float(v) for v in BW.tm(*PLANT)); best = None
    for x in np.arange(pe - 1200, pe + 1201, 50):                                                                                    # the straightest 1.7 km of shore next to today's plant
        m = np.abs(e - x) < 700; te = np.polyfit(e[m], n[m], 1); off = (n[m] - np.polyval(te, e[m])) / math.hypot(1, te[0])
        if best is None or np.ptp(off) < best[0]: best = (np.ptp(off), x, te, m, off)
    _, x, te, m, off = best; d = np.array([1, te[0]]); d /= np.hypot(*d); inl = np.array([d[1], -d[0]])                      # along the shore to the east; inl points inland, to the right
    s = np.array([x, np.polyval(te, x)]); print(f"shore {x - pe:+.0f} m from the plant: {np.degrees(np.arctan2(d[1], d[0])):.1f} degrees north of east, bends within {off.min():.0f} to {off.max():.0f} m of a straight line"); c = s + inl * 1050; q = np.arange(-3600, 3601, 40.0); pts = c + q[:, None] * d; lo, la = BW.inv(pts[:, 0], pts[:, 1])
    lake = 173.9; json.dump(dict(lon=[round(float(v), 6) for v in lo], lat=[round(float(v), 6) for v in la], shore=[[round(float(v), 1) for v in s], [round(float(v), 5) for v in d]], lake_m=lake), open(os.path.join(OUT, "line.json"), "w"))
    g = {"rings": [[[round(float(x), 5), round(float(y), 5)] for x, y in zip(*BW.inv(*(c + np.array([[u * 5400, v * 3000] for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))]) @ np.array([d, -inl])).T))]], "spatialReference": {"wkid": 4326}}
    roads = lambda: [[r["NLF_ID"], r["ROUTE_TYPE"], str(r["ROUTE_NBR"] or "").lstrip("0"), r["STREET_NAME"], r["LANES_NBR"], r["ADT_TOTAL_NBR"], r["CARDINALITY_CD"], [[p[:2] for p in s_] for s_ in r["paths"]]] for r in F.shapes(F.T + "Roadway_Information/Road_Inventory/MapServer/0", "OBJECTID,NLF_ID,ROUTE_TYPE,ROUTE_NBR,STREET_NAME,LANES_NBR,ADT_TOTAL_NBR,CARDINALITY_CD", g, offset=.00008, page=2000)]
    streams = lambda: [[r["gnis_name"], [[p[:2] for p in s_] for s_ in r["paths"]]] for r in ({k.lower(): v for k, v in x.items()} for x in F.shapes(F.NHD + "6", "PERMANENT_IDENTIFIER,GNIS_NAME,FTYPE", g, "GNIS_NAME IS NOT NULL", .00008))]
    def homes():
        q_ = {"where": "1=1", "geometry": json.dumps(g), "geometryType": "esriGeometryPolygon", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": "OBJECTID,LONGITUDE,LATITUDE,OCC_CLS,SQFEET", "returnGeometry": "false", "orderByFields": "OBJECTID", "resultRecordCount": 2000}; out, k = [], 0
        while True:
            f = F.ask(F.ORNL, {**q_, "resultOffset": k})["features"]; out += [[r["attributes"][x] for x in ("OBJECTID", "LONGITUDE", "LATITUDE", "OCC_CLS", "SQFEET")] for r in f]; k += len(f)
            if len(f) < 2000: return [r for r in out if r[1] and r[2]]
    with ThreadPoolExecutor(3) as ex: R, S, B = [f.result() for f in [ex.submit(roads), ex.submit(streams), ex.submit(homes)]]
    json.dump(R, open(os.path.join(OUT, "roads.json"), "w")); json.dump(S, open(os.path.join(OUT, "streams.json"), "w")); np.savez_compressed(os.path.join(OUT, "homes.npz"), id=np.array([x[0] for x in B]), lon=np.array([float(x[1]) for x in B]), lat=np.array([float(x[2]) for x in B]), home=np.array([str(x[3] or "").lower().startswith("res") for x in B]), sqft=np.array([float(x[4] or 0) for x in B], dtype=np.float32), kind=np.array([str(x[3] or "") for x in B]))
    print(len(R), "roads,", len(S), "streams,", len(B), f"buildings; water {np.isin(a, (11,)).mean():.0%} of the map; {time.time() - t0:.0f} s")
if __name__ == "__main__": main()
