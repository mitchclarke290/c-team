#!/usr/bin/env python3
import csv
import hashlib
import json
import os
import sys
import time
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, load_token
from chunked_video_upload import upload_chunked_video

ACT = act_digits("act_265752591")
PAGE_ID = "137970006215171"
IG_ID = "17841401159833017"
PIXEL_ID = "655897538331722"

LOC_PPB_20MI = [{"latitude": 40.0912, "longitude": -74.0479, "radius": 20.0, "distance_unit": "mile"}]

AUDIENCES_RETARGETING = [
    {"id": "52583240417514", "name": "Website Visitors to Jenkinsons.com"},
    {"id": "52583240459114", "name": "Jenkinsons Facebook Followers"},
    {"id": "52583240504114", "name": "Jenkinson's Instagram Audience"},
    {"id": "52601437990714", "name": "Event Engagers | 365d"},
    {"id": "6932519172510", "name": "Holiday Sale 2025 Website Page Visitors"},
    {"id": "6932518587110", "name": "Holiday Sale VIP Voucher Entrees"},
]

def step1_upload_images(token):
    print("=== Step 1: Uploading Images ===")
    img_dir = Path("launches/jenkinsons-holiday-sale-presale/creatives")
    files = {
        "gen_penguin_4x5": img_dir / "general_sale/32548-HolidaySale-IG-1080x1350-Penguin.jpg",
        "gen_ride_4x5": img_dir / "general_sale/32548-HolidaySale-IG-1080x1350-Ride.jpg",
        "gen_penguin_1x1": img_dir / "general_sale/00000-Social_1080x1080-Penguin.jpg",
        "gen_ride_1x1": img_dir / "general_sale/00000-Social_1080x1080-Ride.jpg",
        "vip_penguin_4x5": img_dir / "vip_voucher/32749-Voucher-IG-1080x1350_v2-Penguins.jpg",
        "vip_ride_4x5": img_dir / "vip_voucher/32749-Voucher-IG-1080x1350_v2-Rides.jpg",
        "vip_penguin_9x16": img_dir / "vip_voucher/32749-Voucher-IG-1080x1920_v2-Penguins.jpg",
        "vip_ride_9x16": img_dir / "vip_voucher/32749-Voucher-IG-1080x1920_v2-Rides.jpg",
    }
    
    url = f"https://graph.facebook.com/v23.0/act_{ACT}/adimages"
    hashes = {}
    for key, fpath in files.items():
        if not fpath.exists():
            continue
        with open(fpath, "rb") as f:
            r = requests.post(url, data={"access_token": token}, files={"filename": (fpath.name, f, "image/jpeg")}, timeout=60).json()
            if "images" in r:
                h = list(r["images"].values())[0]["hash"]
                hashes[key] = h
                print(f" -> {key}: {h}")
            else:
                print(f"Upload error {fpath.name}: {r}")
                sys.exit(1)
    return hashes

def step2_upload_videos(token):
    print("=== Step 2: Uploading Videos ===")
    vid_path_4x5 = "launches/jenkinsons-holiday-sale-presale/creatives/videos/Holiday-Sale-1080 x 1350 with text.mp4"
    vid_path_9x16 = "launches/jenkinsons-holiday-sale-presale/creatives/videos/Holiday-Sale-1080 x 1920 with text.mp4"
    
    vids = {}
    vids["vid_4x5"] = upload_chunked_video(f"act_{ACT}", vid_path_4x5, "Jenkinson's Holiday Sale Video 1080x1350")
    vids["vid_9x16"] = upload_chunked_video(f"act_{ACT}", vid_path_9x16, "Jenkinson's Holiday Sale Video 1080x1920")
    return vids

def step3_custom_audience(token):
    print("=== Step 3: Custom Audience Setup ===")
    csv_path = "launches/jenkinsons-holiday-sale-presale/audiences/Jenkinsons_2022-2025_Customers_Deduplicated.csv"
    emails = []
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if row:
                e = row[0].strip().lower()
                if "@" in e and not e.startswith("email"):
                    emails.append(e)
    print(f"Found {len(emails)} emails")
    
    aud_name = "Jenkinson's Holiday Sale Customers (2022-2025)"
    url_list = f"https://graph.facebook.com/v23.0/act_{ACT}/customaudiences?fields=id,name&limit=100"
    r = requests.get(url_list, headers={"Authorization": f"Bearer {token}"}, timeout=60).json()
    aud_id = None
    for a in r.get("data", []):
        if a.get("name") == aud_name:
            aud_id = a["id"]
            print(f"Using existing audience ID: {aud_id}")
            break
            
    if not aud_id:
        url_create = f"https://graph.facebook.com/v23.0/act_{ACT}/customaudiences"
        payload = {
            "name": aud_name,
            "subtype": "CUSTOM",
            "description": "Historical Holiday Sale purchasers 2022-2025 deduplicated",
            "customer_file_source": "USER_PROVIDED_ONLY",
        }
        res = requests.post(url_create, headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=60).json()
        aud_id = res["id"]
        print(f"Created audience ID: {aud_id}")
        
    hashed = [hashlib.sha256(e.encode()).hexdigest() for e in emails]
    url_users = f"https://graph.facebook.com/v23.0/{aud_id}/users"
    res_u = requests.post(url_users, headers={"Authorization": f"Bearer {token}"}, json={"payload": {"schema": ["EMAIL_SHA256"], "data": [[h] for h in hashed]}}, timeout=60).json()
    print("Audience upload result:", res_u)
    return aud_id

def create_creatives(token, hashes, vids):
    print("=== Step 4: Creating Ad Creatives ===")
    creatives = {}
    
    # 1. General Sale Static
    gen_body_1 = (
        "🎁 Unwrap Winter Savings! Jenkinson's Holiday Sale returns November 27 – December 31!\n"
        "Get ready for BIG savings on Boardwalk Bounce Credits, Perky's Package, gift cards, and more!\n"
        "Get a sneak peek at this year's deals before the sale begins!"
    )
    gen_body_2 = (
        "The countdown to Winter Savings is ON!\n"
        "Jenkinson's Holiday Sale returns November 27 – December 31 with deals on your favorite Boardwalk experiences.\n"
        "Take a sneak peek at what's coming!"
    )
    
    c_gen_payload = {
        "name": "General Holiday Sale — Static (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "link_data": {
                "link": "https://jenkinsons.com/2026-holiday-sale/",
                "caption": "jenkinsons.com",
                "image_hash": hashes["gen_penguin_4x5"],
                "attachment_style": "link",
                "call_to_action": {"type": "LEARN_MORE"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [{"text": gen_body_1}, {"text": gen_body_2}],
            "titles": [
                {"text": "Holiday Sale Starts November 27!"},
                {"text": "Your Sneak Peek at Holiday Savings!"},
            ],
            "descriptions": [
                {"text": "Preview our Holiday Sale deals before November 27."},
            ],
        },
    }
    r = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/adcreatives", headers={"Authorization": f"Bearer {token}"}, json=c_gen_payload, timeout=60).json()
    if "id" not in r:
        print("Error creating gen static creative:", r)
        sys.exit(1)
    creatives["gen_static"] = r["id"]
    print(f"Created General Sale Static creative: {r['id']}")
    
    # 2. VIP Voucher Giveaway Static
    vip_body_1 = (
        "🎁 Our Holiday Sale is almost here, and we're giving YOU a chance to WIN a 2027 VIP Voucher!\n"
        "Unwrap Winter Savings November 27 – December 31 with deals on Boardwalk Bounce Credits, Perky's Package, gift cards, and more!\n"
        "Preview the savings and enter for your chance to win today!"
    )
    vip_body_2 = (
        "Big savings are coming to the Boardwalk! 🎁\n"
        "Jenkinson's Holiday Sale returns November 27 – December 31 with special offers on your favorite Boardwalk experiences.\n"
        "Plus, we're giving away a 2027 VIP Voucher! Preview the deals and enter for your chance to win today!"
    )
    
    c_vip_payload = {
        "name": "VIP Voucher Giveaway — Static (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "link_data": {
                "link": "https://jenkinsons.com/2026-holiday-sale/",
                "caption": "jenkinsons.com",
                "image_hash": hashes["vip_penguin_4x5"],
                "attachment_style": "link",
                "call_to_action": {"type": "SIGN_UP"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [{"text": vip_body_1}, {"text": vip_body_2}],
            "titles": [
                {"text": "WIN a 2027 VIP Voucher!"},
                {"text": "Holiday Sale Preview + VIP Giveaway!"},
            ],
            "descriptions": [
                {"text": "Preview the Holiday Sale and enter for a chance to win."},
            ],
        },
    }
    r = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/adcreatives", headers={"Authorization": f"Bearer {token}"}, json=c_vip_payload, timeout=60).json()
    if "id" not in r:
        print("Error creating vip static creative:", r)
        sys.exit(1)
    creatives["vip_static"] = r["id"]
    print(f"Created VIP Voucher Static creative: {r['id']}")
    
    # 3. Holiday Sale Video
    c_vid_payload = {
        "name": "Holiday Sale Video — (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "video_data": {
                "video_id": vids["vid_4x5"],
                "image_hash": hashes["gen_penguin_4x5"],
                "call_to_action": {
                    "type": "LEARN_MORE",
                    "value": {
                        "link": "https://jenkinsons.com/2026-holiday-sale/",
                        "link_caption": "jenkinsons.com",
                    },
                },
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [{"text": gen_body_2}, {"text": gen_body_1}],
            "titles": [
                {"text": "Your Sneak Peek at Holiday Savings!"},
                {"text": "Holiday Sale Starts November 27!"},
            ],
            "descriptions": [
                {"text": "Preview our Holiday Sale deals before November 27."},
            ],
        },
    }
    r = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/adcreatives", headers={"Authorization": f"Bearer {token}"}, json=c_vid_payload, timeout=60).json()
    if "id" not in r:
        print("Error creating video creative:", r)
        sys.exit(1)
    creatives["video"] = r["id"]
    print(f"Created Video creative: {r['id']}")
    
    return creatives

def build_campaigns(token, custom_aud_id, creatives):
    print("=== Step 5: Building Campaigns, Ad Sets, and Ads ===")
    
    # -------------------------------------------------------------
    # Campaign 1: Pre-Sale LPV (PAUSED)
    # -------------------------------------------------------------
    camp1_payload = {
        "name": "AS | Jenkinson's | Meta | Holiday Sale Pre-Sale",
        "objective": "OUTCOME_TRAFFIC",
        "status": "PAUSED",
        "special_ad_categories": [],
        "daily_budget": 4000, # $40.00 CBO
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
    }
    r1 = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/campaigns", headers={"Authorization": f"Bearer {token}"}, json=camp1_payload, timeout=60).json()
    if "id" not in r1:
        print("Error creating Camp 1:", r1)
        sys.exit(1)
    camp1_id = r1["id"]
    print(f"Created Campaign 1 (Pre-Sale LPV): {camp1_id}")
    
    # Define 3 Ad Sets
    adsets_def = [
        {
            "name": "1. Previous Holiday Sale Customers (4.3k List)",
            "targeting": {
                "custom_audiences": [{"id": custom_aud_id}],
                "geo_locations": {"countries": ["US"]},
            },
        },
        {
            "name": "2. Digital Retargeting (Website Visitors & Social Engagers)",
            "targeting": {
                "custom_audiences": [{"id": a["id"]} for a in AUDIENCES_RETARGETING],
                "geo_locations": {"countries": ["US"]},
            },
        },
        {
            "name": "3. Local Prospecting (20mi Radius PPB)",
            "targeting": {
                "geo_locations": {"custom_locations": LOC_PPB_20MI},
                "age_min": 18,
                "age_max": 65,
            },
        },
    ]
    
    camp1_adsets = []
    camp1_ads = []
    
    for adset_info in adsets_def:
        payload = {
            "campaign_id": camp1_id,
            "name": adset_info["name"],
            "status": "ACTIVE",
            "billing_event": "IMPRESSIONS",
            "optimization_goal": "LANDING_PAGE_VIEWS",
            "destination_type": "WEBSITE",
            "promoted_object": {"pixel_id": PIXEL_ID},
            "targeting": adset_info["targeting"],
            "end_time": "2026-11-26T23:59:59-0500",
        }
        r_as = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/adsets", headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=60).json()
        if "id" not in r_as:
            print(f"Error creating adset {adset_info['name']}:", r_as)
            sys.exit(1)
        as_id = r_as["id"]
        camp1_adsets.append({"id": as_id, "name": adset_info["name"]})
        print(f"Created Ad Set: {adset_info['name']} -> {as_id}")
        
        # Create 3 Ads in each Ad Set
        ads_to_create = [
            ("General Holiday Sale — Static", creatives["gen_static"]),
            ("VIP Voucher Giveaway — Static", creatives["vip_static"]),
            ("Holiday Sale Video", creatives["video"]),
        ]
        for ad_name, cr_id in ads_to_create:
            ad_payload = {
                "name": ad_name,
                "adset_id": as_id,
                "creative": {"creative_id": cr_id},
                "status": "ACTIVE",
            }
            r_ad = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/ads", headers={"Authorization": f"Bearer {token}"}, json=ad_payload, timeout=60).json()
            if "id" not in r_ad:
                print(f"Error creating ad {ad_name}:", r_ad)
                sys.exit(1)
            camp1_ads.append({"id": r_ad["id"], "name": ad_name, "adset_id": as_id})
            print(f" -> Created Ad: {ad_name} ({r_ad['id']})")
            
    # -------------------------------------------------------------
    # Campaign 2: Black Friday Live Swap - Purchases (PAUSED)
    # -------------------------------------------------------------
    camp2_payload = {
        "name": "AS | Jenkinson's | Meta | Holiday Sale Live - Purchases",
        "objective": "OUTCOME_SALES",
        "status": "PAUSED",
        "special_ad_categories": [],
        "daily_budget": 4000, # $40.00 CBO
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
    }
    r2 = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/campaigns", headers={"Authorization": f"Bearer {token}"}, json=camp2_payload, timeout=60).json()
    if "id" not in r2:
        print("Error creating Camp 2:", r2)
        sys.exit(1)
    camp2_id = r2["id"]
    print(f"Created Campaign 2 (Black Friday Live Purchases): {camp2_id}")
    
    camp2_adsets = []
    camp2_ads = []
    
    for adset_info in adsets_def:
        payload = {
            "campaign_id": camp2_id,
            "name": adset_info["name"],
            "status": "ACTIVE",
            "billing_event": "IMPRESSIONS",
            "optimization_goal": "OFFSITE_CONVERSIONS",
            "destination_type": "WEBSITE",
            "promoted_object": {
                "pixel_id": PIXEL_ID,
                "custom_event_type": "PURCHASE",
            },
            "targeting": adset_info["targeting"],
        }
        r_as2 = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/adsets", headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=60).json()
        if "id" not in r_as2:
            print(f"Error creating camp2 adset {adset_info['name']}:", r_as2)
            sys.exit(1)
        as2_id = r_as2["id"]
        camp2_adsets.append({"id": as2_id, "name": adset_info["name"]})
        print(f"Created Camp 2 Ad Set: {adset_info['name']} -> {as2_id}")
        
        ads_to_create = [
            ("General Holiday Sale — Static", creatives["gen_static"]),
            ("VIP Voucher Giveaway — Static", creatives["vip_static"]),
            ("Holiday Sale Video", creatives["video"]),
        ]
        for ad_name, cr_id in ads_to_create:
            ad_payload = {
                "name": ad_name,
                "adset_id": as2_id,
                "creative": {"creative_id": cr_id},
                "status": "ACTIVE",
            }
            r_ad2 = requests.post(f"https://graph.facebook.com/v23.0/act_{ACT}/ads", headers={"Authorization": f"Bearer {token}"}, json=ad_payload, timeout=60).json()
            if "id" not in r_ad2:
                print(f"Error creating camp2 ad {ad_name}:", r_ad2)
                sys.exit(1)
            camp2_ads.append({"id": r_ad2["id"], "name": ad_name, "adset_id": as2_id})
            print(f" -> Created Camp 2 Ad: {ad_name} ({r_ad2['id']})")
            
    receipt = {
        "date": "2026-11-20",
        "ad_account_id": f"act_{ACT}",
        "pre_sale_campaign": {
            "id": camp1_id,
            "name": camp1_payload["name"],
            "adsets": camp1_adsets,
            "ads": camp1_ads,
        },
        "live_purchases_campaign": {
            "id": camp2_id,
            "name": camp2_payload["name"],
            "adsets": camp2_adsets,
            "ads": camp2_ads,
        },
        "creatives": creatives,
        "custom_audience_id": custom_aud_id,
    }
    return receipt

if __name__ == "__main__":
    token = load_token()
    print("Starting Jenkinson's Holiday Sale build...")
    hashes = step1_upload_images(token)
    vids = step2_upload_videos(token)
    aud_id = step3_custom_audience(token)
    creatives = create_creatives(token, hashes, vids)
    receipt = build_campaigns(token, aud_id, creatives)
    
    with open("launches/jenkinsons-holiday-sale-presale/result.json", "w") as f:
        json.dump(receipt, f, indent=2)
    print("Successfully built all campaigns! Receipt saved to launches/jenkinsons-holiday-sale-presale/result.json")
