#!/usr/bin/env python3
import json
import sys
import time
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, load_token
from chunked_video_upload import upload_chunked_video

PAGE_ID = "323165047835920"
PIXEL_ID = "823053768707683"
DEST_URL = "https://quote.autoimage.com/bfcm-meta"

# Locations 10mi radius
LOC_BRICK = {"latitude": 40.0583, "longitude": -74.1374, "radius": 10.0, "distance_unit": "mile"}
LOC_EB = {"latitude": 40.4287, "longitude": -74.3985, "radius": 10.0, "distance_unit": "mile"}
LOC_EGG = {"latitude": 39.5273, "longitude": -74.6468, "radius": 10.0, "distance_unit": "mile"}
LOC_SG = {"latitude": 40.1340, "longitude": -74.0415, "radius": 10.0, "distance_unit": "mile"}
LOC_TF = {"latitude": 40.2923, "longitude": -74.0837, "radius": 10.0, "distance_unit": "mile"}

ACCOUNTS = [
    {
        "key": "main",
        "act": act_digits("act_2028558907792338"),
        "camp_name": "AS | AIS | Leads | BFCM | Brick - EB - Egg",
        "budget": 7200, # $72/day
        "adset_name": "Brick, East Brunswick & Egg Harbor (10mi Radius)",
        "locations": [LOC_BRICK, LOC_EB, LOC_EGG],
        "existing_vid": "3637656083059286",
    },
    {
        "key": "sea_girt",
        "act": act_digits("act_1219422206571286"),
        "camp_name": "AS | AIS | Leads | BFCM | Sea Girt",
        "budget": 2400, # $24/day
        "adset_name": "Sea Girt (10mi Radius)",
        "locations": [LOC_SG],
        "existing_vid": None,
    },
    {
        "key": "tinton_falls",
        "act": act_digits("act_792421050533636"),
        "camp_name": "AS | AIS | Leads | BFCM | Tinton Falls",
        "budget": 2400, # $24/day
        "adset_name": "Tinton Falls (10mi Radius)",
        "locations": [LOC_TF],
        "existing_vid": None,
    },
]

PRIMARY_TEXTS = [
    "Auto Image's biggest Black Friday sale runs Mon 11/23 - Mon 11/30! Get $299 installed remote start, up to $500 off PPF, 20% off ceramic tint, and 10% off car audio & gear. Pay in full by 11/27 and install any time after. Visit Brick, East Brunswick, Sea Girt, Tinton Falls, or Egg Harbor City!",
    "Skip freezing morning commutes with $299 installed remote start! Save up to $500 on PPF, 20% on ceramic tint, and 10% on car audio during Auto Image's Black Friday sale (11/23-11/30). Lock in holiday pricing now and schedule your install whenever you want across 5 New Jersey showrooms.",
    "Black Friday deals are live at Auto Image (Mon 11/23 - Mon 11/30)! Save $500 on full PPF, $200 on front PPF, 20% on ceramic tint, and get $299 remote start installed. Pay by Fri 11/27 to lock in your pricing and install any time. Serving Brick, EB, Sea Girt, Tinton Falls, & Egg Harbor.",
    "Upgrade your ride before winter arrives! Auto Image's Black Friday event features $299 remote start installed, 20% off ceramic window tint, and 10% off car audio & truck gear. Pay in full by Friday 11/27 and pick your installation date later. 5 New Jersey showroom locations ready to help you.",
    "Protect your paint from winter salt with $500 off full PPF and $200 off front packages! Auto Image's Black Friday sale also includes $299 remote start and 20% off ceramic tint. Sale ends Mon 11/30. Pay this week, install any time after at Brick, EB, Sea Girt, Tinton Falls, or Egg Harbor."
]

HEADLINES = [
    "Black Friday Sale Is Live",
    "Remote Start $299 Installed",
    "Save Up to $500 on PPF",
    "20% Off Ceramic Window Tint",
    "10% Off Car Audio & Gear"
]

DESCRIPTIONS = [
    "5 NJ locations ready to serve you.",
    "Lock in Black Friday deals today.",
    "Start your car from the kitchen.",
    "Professional in-bay installation.",
    "Pay this week, install anytime."
]

def make_call(method, url, token, payload=None):
    time.sleep(1.2)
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

def upload_account_assets(token, act, existing_vid):
    print(f"\n--- Uploading Assets for act_{act} ---")
    img_path = Path("launches/auto-image-bfcm/creatives/images/AI-Black Friday 1200x1200.png")
    vid_path = Path("launches/auto-image-bfcm/creatives/videos/Auto-Image-Black-Friday-Teaser-Meta-Ad.mp4")
    
    # Upload image
    url_img = f"https://graph.facebook.com/v23.0/act_{act}/adimages"
    with open(img_path, "rb") as f:
        r = requests.post(url_img, data={"access_token": token}, files={"filename": (img_path.name, f, "image/png")}, timeout=60).json()
        img_hash = list(r["images"].values())[0]["hash"]
        print(f"Uploaded Image hash: {img_hash}")
        
    # Upload video
    if existing_vid:
        vid_id = existing_vid
        print(f"Using pre-uploaded video ID: {vid_id}")
    else:
        vid_id = upload_chunked_video(f"act_{act}", str(vid_path), "Auto Image BFCM Teaser")
        print(f"Uploaded Video ID: {vid_id}")
        
    return img_hash, vid_id

def build_account(token, cfg):
    act = cfg["act"]
    print(f"\n>>> PROCESSING ACCOUNT: {cfg['key'].upper()} (act_{act}) <<<")
    
    img_hash, vid_id = upload_account_assets(token, act, cfg["existing_vid"])
    
    # 1. Creatives
    c_img_payload = {
        "name": "Auto Image BFCM — Static (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "link_data": {
                "link": DEST_URL,
                "caption": "quote.autoimage.com",
                "image_hash": img_hash,
                "call_to_action": {"type": "LEARN_MORE"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [{"text": t} for t in PRIMARY_TEXTS],
            "titles": [{"text": h} for h in HEADLINES],
            "descriptions": [{"text": d} for d in DESCRIPTIONS],
        },
    }
    res_img = make_call("POST", f"https://graph.facebook.com/v23.0/act_{act}/adcreatives", token, c_img_payload)
    cr_img_id = res_img["id"]
    print(f"Created Static Creative: {cr_img_id}")
    
    c_vid_payload = {
        "name": "Auto Image BFCM — Video (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "video_data": {
                "video_id": vid_id,
                "image_hash": img_hash,
                "call_to_action": {
                    "type": "LEARN_MORE",
                    "value": {
                        "link": DEST_URL,
                        "link_caption": "quote.autoimage.com",
                    },
                },
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [{"text": t} for t in PRIMARY_TEXTS],
            "titles": [{"text": h} for h in HEADLINES],
            "descriptions": [{"text": d} for d in DESCRIPTIONS],
        },
    }
    res_vid = make_call("POST", f"https://graph.facebook.com/v23.0/act_{act}/adcreatives", token, c_vid_payload)
    cr_vid_id = res_vid["id"]
    print(f"Created Video Creative: {cr_vid_id}")
    
    # 2. Campaign (PAUSED)
    camp_payload = {
        "name": cfg["camp_name"],
        "objective": "OUTCOME_LEADS",
        "status": "PAUSED",
        "special_ad_categories": [],
        "daily_budget": cfg["budget"],
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
    }
    camp_res = make_call("POST", f"https://graph.facebook.com/v23.0/act_{act}/campaigns", token, camp_payload)
    camp_id = camp_res["id"]
    print(f"Created Campaign: {cfg['camp_name']} -> ID: {camp_id} (Status: PAUSED)")
    
    # 3. Ad Set (ACTIVE)
    adset_payload = {
        "campaign_id": camp_id,
        "name": cfg["adset_name"],
        "status": "ACTIVE",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted_object": {
            "pixel_id": PIXEL_ID,
            "custom_event_type": "LEAD",
        },
        "targeting": {
            "geo_locations": {"custom_locations": cfg["locations"]},
            "age_min": 25,
            "age_max": 65,
            "targeting_automation": {"advantage_audience": 0},
        },
    }
    adset_res = make_call("POST", f"https://graph.facebook.com/v23.0/act_{act}/adsets", token, adset_payload)
    adset_id = adset_res["id"]
    print(f"Created Ad Set: {cfg['adset_name']} -> ID: {adset_id} (Status: ACTIVE)")
    
    # 4. Ads (ACTIVE)
    ads = [
        ("Auto Image BFCM — Static Graphic", cr_img_id),
        ("Auto Image BFCM — Teaser Video", cr_vid_id),
    ]
    created_ads = []
    for ad_name, cr_id in ads:
        ad_payload = {
            "name": ad_name,
            "adset_id": adset_id,
            "creative": {"creative_id": cr_id},
            "status": "ACTIVE",
        }
        ad_res = make_call("POST", f"https://graph.facebook.com/v23.0/act_{act}/ads", token, ad_payload)
        created_ads.append({"id": ad_res["id"], "name": ad_name})
        print(f"  -> Created Ad: {ad_name} -> ID: {ad_res['id']} (Status: ACTIVE)")
        
    return {
        "account_id": f"act_{act}",
        "campaign_id": camp_id,
        "campaign_name": cfg["camp_name"],
        "adset_id": adset_id,
        "adset_name": cfg["adset_name"],
        "ads": created_ads,
    }

def main():
    token = load_token()
    results = {}
    for cfg in ACCOUNTS:
        res = build_account(token, cfg)
        results[cfg["key"]] = res
        
    out_path = Path("launches/auto-image-bfcm/meta_result.json")
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nALL META BUILDS COMPLETE! Saved to {out_path}")

if __name__ == "__main__":
    main()
