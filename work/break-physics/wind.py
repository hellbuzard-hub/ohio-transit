"""How often is it too windy? Daily top gusts at four airports from Iowa State's archive of airport weather stations. Reads the web, saves nothing.
Run: python3 work/break-physics/wind.py"""
import csv, io, time, urllib.request
U = "https://mesonet.agron.iastate.edu/cgi-bin/request/daily.py?network={n}&stations={s}&year1=2006&month1=1&day1=1&year2=2026&month2=12&day2=24&var=max_wind_gust_kts&na=blank&format=csv"
for s, n, name in (("CMH", "OH_ASOS", "Columbus"), ("CLE", "OH_ASOS", "Cleveland"), ("CVG", "KY_ASOS", "Cincinnati"), ("MFD", "OH_ASOS", "Mansfield")):
    time.sleep(12); t = urllib.request.urlopen(U.format(n=n, s=s), timeout=60).read().decode(); g = []
    for r in csv.DictReader(io.StringIO(t)):
        try:
            v = float(r["max_wind_gust_kts"]) * 1.15078
            if v < 100: g.append((v, r["day"]))     # over 100 is a broken gauge (183 mph on 2015-09-03)
        except (ValueError, KeyError): pass
    yr = len(g) / 365.25
    print(f"{name:10s} {len(g):5d} days with a reading ({yr:.0f} years): " + ", ".join(f"{lim} mph or more {sum(x[0] >= lim for x in g)} days ({sum(x[0] >= lim for x in g) / yr:.2f} a year)" for lim in (55, 65, 75)) + "; top " + ", ".join(f"{a:.0f} on {d}" for a, d in sorted(g)[::-1][:9]))
