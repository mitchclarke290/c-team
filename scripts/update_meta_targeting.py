import json, requests, sys, time
sys.path.insert(0, "scripts")
from meta_api import load_token

token = load_token()

INTERESTS = [
    {"id": "6003176678152", "name": "Automobiles"},
    {"id": "6003304473660", "name": "SUVs"},
    {"id": "6003092882217", "name": "Trucks"},
    {"id": "6003054884732", "name": "Coupons"},
    {"id": "6003220634758", "name": "Discount stores"},
]

BEHAVIORS = [
    {"id": "6071631541183", "name": "Engaged Shoppers"},
]

# The 3 ad sets
ADSETS = [
    {
        "id": "120253950910810502",
        "name": "Brick, East Brunswick & Egg Harbor (10mi Radius)",
        "account": "Main",
        "locations": [
            {"latitude": 40.0583, "longitude": -74.1374, "radius": 10.0, "distance_unit": "mile"},
            {"latitude": 40.4287, "longitude": -74.3985, "radius": 10.0, "distance_unit": "mile"},
            {"latitude": 39.5273, "longitude": -74.6468, "radius": 10.0, "distance_unit": "mile"},
        ]
    },
    {
        "id": "120251139960420507",
        "name": "Sea Girt (10mi Radius)",
        "account": "Sea Girt",
        "locations": [
            {"latitude": 40.1340, "longitude": -74.0415, "radius": 10.0, "distance_unit": "mile"}
        ]
    },
    {
        "id": "120251846730210223",
        "name": "Tinton Falls (10mi Radius)",
        "account": "Tinton Falls",
        "locations": [
            {"latitude": 40.2923, "longitude": -74.0837, "radius": 10.0, "distance_unit": "mile"}
        ]
    }
]

for as_info in ADSETS:
    as_id = as_info["id"]
    print(f"\nUpdating targeting for {as_info['account']} ad set: {as_id} ({as_info['name']})...")
    
    targeting = {
        "geo_locations": {"custom_locations": as_info["locations"]},
        "age_min": 25,
        "age_max": 65,
        "flexible_spec": [
            {
                "interests": INTERESTS,
                "behaviors": BEHAVIORS,
            }
        ],
        "targeting_automation": {"advantage_audience": 0},
    }
    
    url = f"https://graph.facebook.com/v23.0/{as_id}"
    payload = {"targeting": targeting}
    
    time.sleep(1)
    r = requests.post(url, headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=60).json()
    if r.get("success"):
        print(f" -> Successfully updated targeting on ad set {as_id}!")
    else:
        print(f" -> Error updating {as_id}: {r}")

