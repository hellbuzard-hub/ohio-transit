#!/bin/bash
# Pulls every road crossing the federal inventory lists for the railroad that runs the state-owned line (code CUOH).
# Run from anywhere: bash work/break-railroad/fetch_crossings.sh     Needs curl and a network. Takes a few seconds.
# Source: Federal Railroad Administration, Crossing Inventory, current, https://data.transportation.gov/d/m2f8-22s6
set -e
OUT="$(cd "$(dirname "$0")" && pwd)/data/crossings_cuoh.csv"
F="crossingid,railroadsubdivision,railroadmilepostnumber,countyname,cityname,street,crossingtype,crossingposition,crossingclosed,reportstatus,totaldaylightthrutrains,totalnighttimethrutrains,totalswitchingtrains,movementsperday,trainsperyear,maximumtimetablespeed,minimumspeedrangeovercrossing,maximumspeedrangeovercrossing,numberofmaintracks,numberofsidingtracks,tracksignaled,countroadwaygatearms,countflashinglightpair,wdcode,annualaveragedailytrafficcount,annualaveragedailytrafficyear,latitude,longitude,revisiondate"
curl -sS --fail --max-time 60 -G "https://data.transportation.gov/resource/m2f8-22s6.csv" \
  --data-urlencode "\$select=$F" --data-urlencode "\$where=railroadcode='CUOH' AND statecode='39'" \
  --data-urlencode "\$order=railroadsubdivision,railroadmilepostnumber" --data-urlencode "\$limit=5000" -o "$OUT"
wc -l "$OUT"
