import json
import csv
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
with open(BASE_DIR / "lyon_polygon.json")as f:polygon=json.load(f)
with open(BASE_DIR / "truck_gps.json")as f:gps_data=json.load(f)
lat_min = min(p["lat"]for p in polygon)
lat_max = max(p["lat"]for p in polygon)
lon_min = min(p["lon"]for p in polygon)
lon_max = max(p["lon"]for p in polygon)
def bounding_box(lat, lon):
    return lat_min<= lat <= lat_max and lon_min<= lon <= lon_max
def ray_casting(lat,lon):
    inside= False
    for i in range(len(polygon)-1):
        a= polygon[i]
        b=polygon[i+1]
        if (a["lat"]>lat) != (b["lat"]>lat):
            x=a["lon"]+(lat - a["lat"]) * (b["lon"]-a["lon"])/(b["lat"]-a["lat"])
            if lon<x:
                inside= not inside
    return inside
for point in gps_data:
    lat=point["lat"]
    lon=point["lon"]
    if bounding_box(lat, lon) and ray_casting(lat,lon):
        print("[ALERT ZFE]", point)
    else:
        print("[OUT]", point)
print("MOTEUR SAFETY")

events = []

with open(BASE_DIR / "accelerometer_data.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        try:
            acc_y = float(row["acc_y"])
        except (ValueError, TypeError, KeyError):
            continue

        if abs(acc_y) < 0.2:
            acc_y = 0

        if acc_y < -2.5:
            print("[ALERT SAFETY]", row["timestamp"], acc_y)
            events.append({
                "timestamp": row["timestamp"],
                "acc_y": acc_y
            })

score = {
    "harsh_braking_count": len(events),
    "events": events
}

with open(BASE_DIR / "daily_score.json", "w") as f:
    json.dump(score, f, indent=4)

print("Daily score generated")
