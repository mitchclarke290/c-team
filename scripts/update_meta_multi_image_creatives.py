#!/usr/bin/env python3
import json
import sys
import time
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, load_token

PAGE_ID = "323165047835920"
DEST_URL = "https://quote.autoimage.com/bfcm-meta"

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

ACCOUNTS = [
    {
        "name": "Main",
        "act": act_digits("act_2028558907792338"),
        "ad_id": "120253950911170502",
    },
    {
        "name": "Sea Girt",
        "act": act_digits("act_1219422206571286"),
        "ad_id": "120251139960770507",
    },
    {
        "name": "Tinton Falls",
        "act": act_digits("act_792421050533636"),
        "ad_id": "120251846730580223",
    },
]

IMG_FILES = {
    "square": "launches/auto-image-bfcm/creatives/images/AI-Black Friday 1200x1200.png",
    "landscape": "launches/auto-image-bfcm/creatives/images/AI-Black Friday 1200x628.png",
    "portrait": "launches/auto-image-bfcm/creatives/images/AI-Black Friday 960x1200.png",
}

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

def upload_images(token, act):
    print(f"\nUploading 3 image sizes to act_{act}...")
    url_img = f"https://graph.facebook.com/v23.0/act_{act}/adimages"
    hashes = {}
    for key, p in IMG_FILES.items():
        with open(p, "rb") as f:
            r = requests.post(url_img, data={"access_token": token}, files={"filename": (Path(p).name, f, "image/png")}, timeout=60).json()
            h = list(r["images"].values())[0]["hash"]
            hashes[key] = h
            print(f"  -> {key} ({Path(p).name}): {h}")
    return hashes

def main():
    token = load_token()
    updated_ads = {}
    
    for acc in ACCOUNTS:
        act = acc["act"]
        ad_id = acc["ad_id"]
        print(f"\n=== Processing {acc['name']} (act_{act}) ===")
        
        hashes = upload_images(token, act)
        
        # Create Multi-Size AdCreative
        c_payload = {
            "name": "Auto Image BFCM — 3 Image Sizes (Multi-Text)",
            "object_story_spec": {
                "page_id": PAGE_ID,
                "link_data": {
                    "link": DEST_URL,
                    "caption": "quote.autoimage.com",
                    "image_hash": hashes["square"],
                    "call_to_action": {"type": "LEARN_MORE"},
                },
            },
            "asset_feed_spec": {
                "optimization_type": "DEGREES_OF_FREEDOM",
                "images": [
                    {"hash": hashes["square"]},
                    {"hash": hashes["landscape"]},
                    {"hash": hashes["portrait"]},
                ],
                "bodies": [{"text": t} for t in PRIMARY_TEXTS],
                "titles": [{"text": h} for h in HEADLINES],
                "descriptions": [{"text": d} for d in DESCRIPTIONS],
            },
        }
        res_cr = make_call("POST", f"https://graph.facebook.com/v23.0/act_{act}/adcreatives", token, c_payload)
        cr_id = res_cr["id"]
        print(f"Created Multi-Size Creative: {cr_id}")
        
        # Update Ad
        res_ad = make_call("POST", f"https://graph.facebook.com/v23.0/{ad_id}", token, {"creative": {"creative_id": cr_id}})
        if res_ad.get("success"):
            print(f"Successfully updated Ad {ad_id} with creative {cr_id}!")
            updated_ads[acc["name"]] = {"ad_id": ad_id, "creative_id": cr_id, "hashes": hashes}
        else:
            print(f"Failed to update ad {ad_id}: {res_ad}")
            sys.exit(1)

    print("\nALL ADS SUCCESSFULLY UPDATED WITH ALL 3 IMAGE SIZES!")
    print(json.dumps(updated_ads, indent=2))

if __name__ == "__main__":
    main()
