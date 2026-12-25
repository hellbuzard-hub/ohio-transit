#!/bin/bash
# Pulls miles between breakdowns, by type of train, from New York's two big commuter railroads.
# Run from anywhere: bash work/break-railroad/fetch_reliability.sh     Needs curl and a network. Takes a few seconds.
# Sources: https://data.ny.gov/d/cpjs-d6ua (Long Island Rail Road) and https://data.ny.gov/d/4qd6-ptxx (Metro-North)
set -e
D="$(cd "$(dirname "$0")" && pwd)/data"; mkdir -p "$D"
curl -sS --fail --max-time 60 "https://data.ny.gov/resource/cpjs-d6ua.csv?\$limit=5000&\$order=month" -o "$D/mdbf_lirr.csv"
curl -sS --fail --max-time 60 "https://data.ny.gov/resource/4qd6-ptxx.csv?\$limit=5000&\$order=month" -o "$D/mdbf_metro_north.csv"
wc -l "$D"/mdbf_*.csv
