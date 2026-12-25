"""Which parcels touch the two Jeffersonville listing points, and which big parcels sit between them?"""
import json, math, urllib.parse, urllib.request
U="https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0/query"
def q(**k):
    k.update(f="json",where="1=1",returnGeometry="false",outFields="LocalParcelID,SitusAddressAll,MailAddressAll,LandArea,Shape__Area,StateLUC")
    r=urllib.request.Request(U,data=urllib.parse.urlencode(k).encode(),headers={"User-Agent":"Mozilla/5.0"});return json.load(urllib.request.urlopen(r,timeout=40)).get("features",[])
for n,x,y in(("M2C2",-83.5794,39.6216),("Destination Outlets",-83.59992,39.61978)):
    print("==",n)
    for f in q(geometry=f"{x},{y}",geometryType="esriGeometryPoint",inSR=4326,spatialRel="esriSpatialRelIntersects",distance=250,units="esriSRUnit_Meter"):
        a=f["attributes"];print(a["LocalParcelID"],a["SitusAddressAll"],"|",a["MailAddressAll"],"|",a["LandArea"],round(a["Shape__Area"]/43560,1),"ac",a["StateLUC"])
print("== Amazon's mailing address in Fayette County")
k=dict(f="json",where="County LIKE '%ayette%' AND MailAddressAll LIKE '%80416%'",returnGeometry="false",outFields="County,LocalParcelID,SitusAddressAll,MailAddressAll,LandArea,Shape__Area")
r=urllib.request.Request(U,data=urllib.parse.urlencode(k).encode(),headers={"User-Agent":"Mozilla/5.0"})
for f in json.load(urllib.request.urlopen(r,timeout=60)).get("features",[]):print(f["attributes"])
