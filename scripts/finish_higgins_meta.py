#!/usr/bin/env python3
import json
import sys
import time
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, load_token

ACT = act_digits("1141826954733524")
CAMP_ID = "120255586746650416"
PAGE_ID = "338073153295599"
PIXEL_ID = "1767132380986634"
DEST_URL = "https://higginshauling.com/"

def make_call(method, url, token, payload=None):
    time.sleep(1)
    headers = {"Authorization": f"Bearer {token}"}
    if method == "POST":
        r = requests.post(url, headers=headers, json=payload, timeout=60)
    else:
        r = requests.get(url, headers=headers, timeout=60)
    res = r.json()
    if "error" in res:
        print(f"API Error ({r.status_code}): {res}")
        if res["error"].get("code") == 17:
            print("Rate limit, waiting 60s...")
            time.sleep(60)
            return make_call(method, url, token, payload)
        sys.exit(1)
    return res

def upload_images(token):
    print("Uploading images to Meta...")
    files = {
        "contractors_1x1": "launches/higgins-bfcm-2026/creatives/contractors_1x1.png",
        "contractors_4x5": "launches/higgins-bfcm-2026/creatives/contractors_4x5.png",
        "contractors_9x16": "launches/higgins-bfcm-2026/creatives/contractors_9x16.png",
        "contractors_191": "launches/higgins-bfcm-2026/creatives/contractors_1.91x1.png",
        "needdump_1x1": "launches/higgins-bfcm-2026/creatives/needdump_1x1.png",
        "needdump_4x5": "launches/higgins-bfcm-2026/creatives/needdump_4x5.png",
        "needdump_9x16": "launches/higgins-bfcm-2026/creatives/needdump_9x16.png",
        "needdump_191": "launches/higgins-bfcm-2026/creatives/needdump_1.91x1.png",
    }
    url_img = f"https://graph.facebook.com/v23.0/act_{ACT}/adimages"
    hashes = {}
    for k, p in files.items():
        with open(p, "rb") as f:
            r = requests.post(url_img, data={"access_token": token}, files={"filename": (Path(p).name, f, "image/png")}, timeout=60).json()
            h = list(r["images"].values())[0]["hash"]
            hashes[k] = h
            print(f"  -> {k}: {h}")
    return hashes

def main():
    token = load_token()
    hashes = upload_images(token)
    
    home_texts = [
        "Getting your home ready for holiday guests? Clear out the garage, basement, or renovation debris with ease. Rent a 10, 15, 20, or 30-yard roll-off dumpster from Higgins Hauling and take $25 off with code SMALLBIZ25. Valid for bookings placed between November 25 and November 30 only.",
        "Holiday cleanouts just got much easier for Central New Jersey homeowners. Book your roll-off dumpster online and save $25 with coupon code SMALLBIZ25 through November 30. We deliver dependable, prompt service across Monmouth, Ocean, Mercer, and Middlesex Counties.",
        "Do not let clutter take over your holiday season. Whether clearing attic storage or finishing a fall home remodel, Higgins Hauling has the right roll-off container for your project. Use promo code SMALLBIZ25 at checkout to save $25 on your dumpster booking between Nov 25 and Nov 30.",
        "Tackle that big home cleanout project before the holidays arrive. Our roll-off dumpsters come with seven days included and clear, published tonnage allowances. Save $25 on your rental when you book between November 25 and November 30 using promo code SMALLBIZ25.",
        "Planning a major pre-holiday cleanout? Higgins Hauling offers upfront rates starting at $425 with weight allowances and seven full rental days included. Reserve your container online from our Freehold yard, apply coupon code SMALLBIZ25 at checkout, and take $25 off through November 30."
    ]
    home_headlines = [
        "Save $25 With Code SMALLBIZ25",
        "Holiday Home Cleanout Dumpsters",
        "$25 Off Dumpster Rentals in NJ",
        "10 to 30 Yard Roll-Off Rentals",
        "Upfront Rates From $425"
    ]
    home_descs = [
        "Use code SMALLBIZ25 by Nov 30",
        "7-day rental with tons included",
        "Monmouth, Ocean, Mercer & Middx",
        "Transparent pricing, no brokers",
        "Reserve your container online"
    ]
    
    contractor_texts = [
        "Keep your residential remodeling and roofing jobs running smoothly without debris pileups. Rent a heavy-duty 20 or 30-yard roll-off container from Higgins Hauling and save $25 with promo code SMALLBIZ25. Offer valid for bookings placed November 25 through November 30.",
        "Contractors across Central New Jersey rely on Higgins Hauling for transparent pricing and on-time container delivery. Take $25 off your next roll-off rental with code SMALLBIZ25 when you book between November 25 and 30.",
        "When you have deadlines to hit, you need dependable waste hauling on your job site. Higgins Hauling provides 10, 15, 20, and 30-yard roll-off containers with generous tonnage allowances and clear pricing. Book online using code SMALLBIZ25 to save $25 on your rental between Nov 25 and Nov 30.",
        "Stop dealing with national brokers who add surprise fees. Higgins Hauling operates directly out of Freehold with published rate cards and seven-day rental terms. Use coupon code SMALLBIZ25 at checkout to receive $25 off any dumpster booked between November 25 and 30.",
        "Managing a kitchen gut, roof tear-off, or light demolition project? Higgins Hauling delivers 20 and 30-yard roll-off containers capable of handling heavy construction debris. Schedule your drop online, apply code SMALLBIZ25 to save $25 through November 30, and keep your crew moving forward."
    ]
    contractor_headlines = [
        "Save $25 With Promo SMALLBIZ25",
        "Contractor Roll-Off Dumpsters",
        "20 & 30 Yard Job Site Bins",
        "Keep Your Job Site on Schedule",
        "Central NJ Contractor Hauling"
    ]
    contractor_descs = [
        "Code SMALLBIZ25 valid Nov 25-30",
        "3 to 4 tons included on 20/30yd",
        "Monmouth, Ocean, Mercer, Middx",
        "Direct dispatch, Freehold yard",
        "No broker markups or hidden fees"
    ]

    home_interests = [
        {"id": "6003234413249", "name": "Home improvement"},
        {"id": "6003470511564", "name": "Do it yourself (DIY)"},
        {"id": "6003132926214", "name": "Furniture"},
        {"id": "6003343997689", "name": "Home Appliances"},
        {"id": "6003053056644", "name": "Gardening"},
    ]
    
    contractor_interests = [
        {"id": "6003395414271", "name": "Construction"},
        {"id": "6002884511422", "name": "Small business"},
    ]

    # Create Creatives
    c_home_payload = {
        "name": "Holiday Home Cleanouts — Multi-Size Static",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "link_data": {
                "link": DEST_URL,
                "caption": "higginshauling.com",
                "image_hash": hashes["needdump_1x1"],
                "call_to_action": {"type": "ORDER_NOW"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "images": [
                {"hash": hashes["needdump_1x1"]},
                {"hash": hashes["needdump_191"]},
                {"hash": hashes["needdump_4x5"]},
            ],
            "bodies": [{"text": t} for t in home_texts],
            "titles": [{"text": h} for h in home_headlines],
            "descriptions": [{"text": d} for d in home_descs],
        },
    }
    res_c_home = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/adcreatives", token, c_home_payload)
    cr_home_id = res_c_home["id"]
    print(f"Created Creative (Home Cleanouts): {cr_home_id}")
    
    c_contractor_payload = {
        "name": "Contractor Job Sites — Multi-Size Static",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "link_data": {
                "link": DEST_URL,
                "caption": "higginshauling.com",
                "image_hash": hashes["contractors_1x1"],
                "call_to_action": {"type": "ORDER_NOW"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "images": [
                {"hash": hashes["contractors_1x1"]},
                {"hash": hashes["contractors_191"]},
                {"hash": hashes["contractors_4x5"]},
            ],
            "bodies": [{"text": t} for t in contractor_texts],
            "titles": [{"text": h} for h in contractor_headlines],
            "descriptions": [{"text": d} for d in contractor_descs],
        },
    }
    res_c_contr = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/adcreatives", token, c_contractor_payload)
    cr_contr_id = res_c_contr["id"]
    print(f"Created Creative (Contractor Job Sites): {cr_contr_id}")

    # Ad Sets
    adsets_data = [
        {
            "name": "Holiday Home Cleanouts",
            "interests": home_interests,
            "creative_id": cr_home_id,
            "ad_name": "Holiday Home Cleanouts — Promo"
        },
        {
            "name": "Contractor Job Sites",
            "interests": contractor_interests,
            "creative_id": cr_contr_id,
            "ad_name": "Contractor Job Sites — Promo"
        }
    ]

    created_adsets = []
    created_ads = []

    for as_info in adsets_data:
        as_payload = {
            "campaign_id": CAMP_ID,
            "name": as_info["name"],
            "status": "ACTIVE",
            "billing_event": "IMPRESSIONS",
            "optimization_goal": "OFFSITE_CONVERSIONS",
            "destination_type": "WEBSITE",
            "promoted_object": {
                "pixel_id": PIXEL_ID,
                "custom_event_type": "PURCHASE"
            },
            "targeting": {
                "geo_locations": {
                    "regions": [{"key": "24"}] # New Jersey
                },
                "age_min": 25,
                "age_max": 65,
                "flexible_spec": [
                    {
                        "interests": as_info["interests"],
                        "behaviors": [{"id": "6071631541183", "name": "Engaged Shoppers"}]
                    }
                ],
                "targeting_automation": {"advantage_audience": 0}
            },
            "end_time": "2026-11-30T23:59:59-0500"
        }
        res_as = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/adsets", token, as_payload)
        as_id = res_as["id"]
        created_adsets.append({"id": as_id, "name": as_info["name"]})
        print(f"Created Ad Set: {as_info['name']} -> {as_id} (Status: ACTIVE)")
        
        # Create Ad
        ad_payload = {
            "name": as_info["ad_name"],
            "adset_id": as_id,
            "creative": {"creative_id": as_info["creative_id"]},
            "status": "ACTIVE"
        }
        res_ad = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/ads", token, ad_payload)
        created_ads.append({"id": res_ad["id"], "name": as_info["ad_name"]})
        print(f"  -> Created Ad: {as_info['ad_name']} -> {res_ad['id']} (Status: ACTIVE)")

    res_final = {
        "account_id": f"act_{ACT}",
        "campaign_id": CAMP_ID,
        "campaign_name": "AS | HHC | Sales | BFCM 2026",
        "adsets": created_adsets,
        "ads": created_ads,
        "creatives": {"home": cr_home_id, "contractor": cr_contr_id}
    }
    
    with open("launches/higgins-bfcm-2026/meta_result.json", "w") as f:
        json.dump(res_final, f, indent=2)
    print("Meta build finished successfully!")

if __name__ == "__main__":
    main()
