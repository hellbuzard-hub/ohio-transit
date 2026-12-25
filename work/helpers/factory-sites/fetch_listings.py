"""Step 1. Download the state's listed land sites and keep the ones near I-71.

Run: python3 fetch_listings.py        (needs the internet, about 20 seconds)
Writes raw/siteohio_24.csv   the 24 SiteOhio Authenticated sites, with miles from I-71
       raw/near_i71.csv      every listed land site of 10 acres or more within 8 miles of I-71
Source: JobsOhio's public property database, https://properties.zoomprospector.com/OHIO
"""
import csv, os
import zp
from geo import load_i71, nearest_on_i71

HERE = os.path.dirname(os.path.abspath(__file__))
line = load_i71()
COLS = ["i71_mile", "miles_from_i71", "name", "city", "county", "min_acres", "max_acres", "lat", "lon",
        "siteohio_authenticated", "listing_changed", "site_id", "link"]


def row(s):
    mile, off = nearest_on_i71(line, s["Lng"], s["Lat"])
    return {"i71_mile": round(mile, 1), "miles_from_i71": round(off, 2), "name": (s["Name"] or s["Street1"] or "").strip(),
            "city": s["CityName"], "county": (s["CountyName"] or "").replace(" County", ""),
            "min_acres": round((s["MinSize"] or 0) / 43560, 1), "max_acres": round((s["MaxSize"] or 0) / 43560, 1),
            "lat": round(s["Lat"], 5), "lon": round(s["Lng"], 5), "siteohio_authenticated": "yes" if s["IsFeatured"] else "no",
            "listing_changed": (s["DateModified"] or "")[:10], "site_id": s["SiteID"], "link": zp.page_url(s["SiteID"])}


def write(name, rows):
    with open(os.path.join(HERE, "raw", name), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)


auth = sorted((row(s) for s in zp.search_land(None, featured=True)["results"] if s["Lat"]), key=lambda r: r["miles_from_i71"])
write("siteohio_24.csv", auth)
land = [row(s) for s in zp.search_land(10)["results"] if s["Lat"]]
near = sorted((r for r in land if r["miles_from_i71"] <= 8), key=lambda r: (r["i71_mile"], r["miles_from_i71"]))
write("near_i71.csv", near)
print(len(auth), "SiteOhio Authenticated sites in Ohio;", sum(r["miles_from_i71"] <= 1 for r in auth), "within 1 mile of I-71;",
      sum(r["miles_from_i71"] <= 5 for r in auth), "within 5 miles; the closest is", auth[0]["name"], "at", auth[0]["miles_from_i71"], "miles")
print(len(land), "listed land sites of 10 acres or more in Ohio;", len(near), "within 8 miles of I-71;",
      sum(r["miles_from_i71"] <= 1 for r in near), "within 1 mile")
