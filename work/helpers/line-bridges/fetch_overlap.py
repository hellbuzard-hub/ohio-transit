"""Downtown Columbus: for about 1.3 miles I-71 shares its road with I-70. ODOT files that stretch under I-70,
so this reads I-70's two lines in Franklin County. build_table.py uses them to place the bridges there.

Run: python3 fetch_overlap.py
Source: https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0
"""
import json, os
from fetch_odot import ask, DATA
d = ask("Roadway_Information/Road_Inventory/MapServer/0", where="ROUTE_TYPE='IR' AND ROUTE_NBR='00070' AND COUNTY_CD='FRA'",
        outFields="NLF_ID,COUNTY_CD,CARDINALITY_CD,CTL_BEGIN_NBR,CTL_END_NBR,STL_BEGIN_NBR,STL_END_NBR,MEDIAN_TYPE_CD,MEDIAN_WIDTH_NBR,LANES_NBR,"
                  "SURFACE_WIDTH_LEFT,SURFACE_WIDTH_RIGHT,ROADWAY_WIDTH,OVERLAP_INDICATOR,AREA_CODE_NBR", returnGeometry="true", returnM="true")
json.dump(d["features"], open(os.path.join(DATA, "i70_fra.json"), "w"))
print(len(d["features"]), "pieces of I-70 in Franklin County saved")
