"""Small helper to read JobsOhio's public property database ("Ohio Prospector").

The database sits behind JobsOhio's site-selection page:
    https://www.jobsohio.com/site-selection  ->  https://properties.zoomprospector.com/OHIO
It needs the page's own session cookie, so we open the page first, like a browser does.
Nothing here logs in, and nothing is sent except a search and a map point.
"""
import http.cookiejar, json, time, urllib.request

BASE = "https://properties.zoomprospector.com"
SUBSET = "3F34A604-B617-4C58-9ACF-50D8412948BC"   # JobsOhio's id inside the tool, read from the page
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
_opener = None


def opener():
    global _opener
    if _opener is None:
        jar = http.cookiejar.CookieJar()
        _opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        _opener.addheaders = [("User-Agent", UA), ("Referer", BASE + "/OHIO"), ("Origin", BASE)]
        _opener.open(BASE + "/OHIO", timeout=90).read()          # sets the session cookie
    return _opener


def get(path, tries=3):
    for k in range(tries):
        try:
            with opener().open(BASE + "/api/" + path, timeout=150) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:                                   # slow service: wait and retry
            err = e
            time.sleep(3 + 3 * k)
    raise err


def post(path, body):
    req = urllib.request.Request(BASE + "/api/" + path, data=json.dumps(body).encode(),
                                 headers={"content-type": "application/json"}, method="POST")
    with opener().open(req, timeout=150) as r:
        return json.loads(r.read().decode("utf-8"))


def search_land(min_acres, featured=None):
    """All land listings whose largest lot is at least min_acres. featured=True gives SiteOhio Authenticated only."""
    body = {"SortDirection": True, "Keywords": "", "ZipCode": "", "lang": "en", "page": 1, "PropertyType": "",
            "PolyPoints": "", "GeoEntityList": "", "RegionsList": "", "StartRowID": 1, "EndRowID": 3000, "pUnits": 3000,
            "SortBy": "featured", "SubsetToken": "OHIO", "IsFeatured": featured, "IsBuilding": False,
            "MinSize": int(min_acres * 43560) if min_acres else None, "subsetid": SUBSET}
    return post("properties?sst=OHIO", body)


def listing(site_id):
    return get(f"properties/OHIO/{site_id}?customerid=467&sst=OHIO")


def drive_time_report(kind, lat, lon, minutes=45):
    """kind 1 = jobs by industry, 2 = people and labor force. Area reached by car in `minutes` from the point."""
    return get(f"report/country/1/report-type/{kind}/drivetime/{minutes}/{lat}/{lon}"
               f"?subsetid={SUBSET}&dtClient=3&dtMode=car&dtDirection=origin&sst=OHIO")


def page_url(site_id):
    return f"{BASE}/OHIO/property/site/{site_id}"
