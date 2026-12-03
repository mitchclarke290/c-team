#!/usr/bin/env python3
"""
Build Jenkinson's Holiday Sale Pre-Sale and Live Swap Meta campaigns in act_265752591.
"""
import csv
import hashlib
import json
import os
import sys
import time
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, graph, load_token

ACT = act_digits("act_265752591")
PAGE_ID = "137970006215171"
IG_ID = "17841401159833017"
PIXEL_ID = "655897538331722"

LOC_PPB_20MI = [{"latitude": 40.0912, "longitude": -74.0479, "radius": 20.0, "distance_unit": "mile"}]

def upload_images(token: str) -> dict[str, str]:
    print("--- Uploading Static Images ---")
    img_dir = Path("launches/jenkinsons-holiday-sale-presale/creatives")
    hashes = {}
    
    # We want to upload:
    # 1. General Sale Penguin 4:5
    # 2. General Sale Ride 4:5
    # 3. VIP Voucher Penguin 4:5
    # 4. VIP Voucher Ride 4:5
    # Also 1:1 and 9:16
    files_to_upload = {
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
    for key, fpath in files_to_upload.items():
        if not fpath.exists():
            print(f"Warning: {fpath} not found")
            continue
        with open(fpath, "rb") as f:
            files = {"filename": (fpath.name, f, "image/jpeg")}
            data = {"access_token": token}
            r = requests.post(url, data=data, files=files, timeout=60)
            res = r.json()
            if "images" in res:
                img_hash = list(res["images"].values())[0]["hash"]
                hashes[key] = img_hash
                print(f"Uploaded {key} ({fpath.name}) -> hash: {img_hash}")
            else:
                print(f"Error uploading {fpath.name}: {res}")
                sys.exit(1)
                
    return hashes

def upload_videos(token: str) -> dict[str, str]:
    from chunked_video_upload import upload_chunked_video
    print("--- Uploading Videos ---")
    vid_path_4x5 = Path("launches/jenkinsons-holiday-sale-presale/creatives/videos/Holiday-Sale-1080 x 1350 with text.mp4")
    vid_path_9x16 = Path("launches/jenkinsons-holiday-sale-presale/creatives/videos/Holiday-Sale-1080 x 1920 with text.mp4")
    
    vids = {}
    if vid_path_4x5.exists():
        vids["vid_4x5"] = upload_chunked_video(f"act_{ACT}", str(vid_path_4x5), "Jenkinson's Holiday Sale Video 1080x1350")
    if vid_path_9x16.exists():
        vids["vid_9x16"] = upload_chunked_video(f"act_{ACT}", str(vid_path_9x16), "Jenkinson's Holiday Sale Video 1080x1920")
    return vids

def create_or_get_custom_audience(token: str) -> str:
    print("--- Creating / Updating Custom Audience for 4.3k Customers ---")
    csv_path = Path("launches/jenkinsons-holiday-sale-presale/audiences/Jenkinsons_2022-2025_Customers_Deduplicated.csv")
    emails = []
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            e = row[0].strip().lower()
            if "@" in e and not e.startswith("email"):
                emails.append(e)
                
    print(f"Read {len(emails)} clean customer emails.")
    
    aud_name = "Jenkinson's Holiday Sale Customers (2022-2025)"
    # Check if audience already exists
    url_list = f"https://graph.facebook.com/v23.0/act_{ACT}/customaudiences?fields=id,name&limit=100"
    r = requests.get(url_list, headers={"Authorization": f"Bearer {token}"}, timeout=60).json()
    aud_id = None
    for a in r.get("data", []):
        if a.get("name") == aud_name:
            aud_id = a["id"]
            print(f"Found existing custom audience: {aud_id}")
            break
            
    if not aud_id:
        url_create = f"https://graph.facebook.com/v23.0/act_{ACT}/customaudiences"
        payload = {
            "name": aud_name,
            "subtype": "CUSTOM",
            "description": "Historical Holiday Sale purchasers 2022-2025 deduplicated",
            "customer_file_source": "USER_PROVIDED_ONLY",
        }
        r_create = requests.post(url_create, headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=60).json()
        if "id" in r_create:
            aud_id = r_create["id"]
            print(f"Created custom audience: {aud_id}")
        else:
            print(f"Failed to create custom audience: {r_create}")
            sys.exit(1)
            
    # Upload hashed emails in batches of 5000
    hashed_emails = [hashlib.sha256(e.encode()).hexdigest() for e in emails]
    url_users = f"https://graph.facebook.com/v23.0/{aud_id}/users"
    upload_payload = {
        "payload": {
            "schema": ["EMAIL_SHA256"],
            "data": [[h] for h in hashed_emails]
        }
    }
    r_users = requests.post(url_users, headers={"Authorization": f"Bearer {token}"}, json=upload_payload, timeout=60).json()
    print("Audience upload response:", r_users)
    return aud_id

if __name__ == "__main__":
    token = load_token()
    print("Testing setup...")
    hashes = upload_images(token)
    vids = upload_videos(token)
    aud_id = create_or_get_custom_audience(token)
    
    with open("launches/jenkinsons-holiday-sale-presale/uploaded_assets.json", "w") as f:
        json.dump({"hashes": hashes, "vids": vids, "custom_audience_id": aud_id}, f, indent=2)
    print("Assets uploaded and saved to uploaded_assets.json")
