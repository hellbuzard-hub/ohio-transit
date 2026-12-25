# Factory sites on I-71: ROUGH, saved early (not finished)

Status on December 25, 2026, 4:40 am: sources found and working. The 20 sites and the ranking are being built now.

## Found so far (each page was opened)

- **No SiteOhio site sits on I-71.** The state lists 24 SiteOhio Authenticated sites today (23 land, 1 building). The closest to I-71 is Fredericktown Industrial Park, 6.3 miles off. Proof: `python3 fetch_listings.py`, table in raw/siteohio_24.csv. Source: JobsOhio's property database, https://properties.zoomprospector.com/OHIO (reached from https://www.jobsohio.com/site-selection).
- **But the same state database lists 1,090 land sites of 10 acres or more, and 147 are within 8 miles of I-71, 22 within 1 mile.** Table: raw/near_i71.csv. These are the real listings the 20 sites start from.
- **Empty stretches with no listing within 3 miles:** mile 67 to 97 (Madison County), mile 132 to 186 (Morrow and Richland counties), mile 211 to 229 (Medina). Small listings exist on other sites at Marengo (exit 140), Mount Gilead (exit 151) and Mansfield (exit 173); not yet opened.
- **Workers:** the same database gives the labor force inside a 45-minute drive of any point (Applied Geographic Solutions, 2026). Example: 827,025 workers within 45 minutes of the Jeffersonville megasite.
- **What Ohio buys from abroad (2024, Cleveland Fed, from U.S. Census trade data):** medicines $8.95 billion in, $1.00 billion out; motor vehicle parts $8.77 billion in, $5.33 billion out; general machinery $4.04 billion in, $2.45 billion out; heating and cooling equipment $1.11 billion in, $0.25 billion out; metalworking machines $1.26 billion in, $0.72 billion out. Source: https://www.clevelandfed.org/publications/cleveland-fed-district-data-brief/2025/cfddb-20251128-ohios-international-trade-relationships (tables A1 and A2).

## Could not find yet

- The U.S. Census trade tables by product for Ohio for 2025: the data service now asks for a key, and the old web table stops at 2014.
- County labor force from the Bureau of Labor Statistics: the site refused the download.

Still to do: sites.geojson (20 points), goods.csv, power lines near each site, the ranking of the best five, the proof script.
