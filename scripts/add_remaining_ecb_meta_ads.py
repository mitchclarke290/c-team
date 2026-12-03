#!/usr/bin/env python3
"""
Add the remaining 5 creatives (1-25, 3-7, 1-31, 1-53, 3-2) from B2B26 LAL ad set
to each of the 5 ad sets in campaign 52517278312638 (AS | ECB | Meta | Purchase | Busy Season),
bringing the total to 10 ads per ad set (50 ads total), all PAUSED.
"""
import json
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS
from meta_api import act_digits, graph, load_token

ACT = act_digits("act_10100936830635952")
PAGE_ID = "503918629684295"
IG_ID = "17841400823656381"
CAMP_ID = "52517278312638"

ADSETS = [
    {
        "name": "1. High-Protein Achievers (Interests)",
        "id": "52517278315838",
        "copy_key": "hp",
    },
    {
        "name": "2. Time-Starved Professionals (Interests)",
        "id": "52517278408838",
        "copy_key": "pro",
    },
    {
        "name": "3. Active Health-Conscious Households (Interests)",
        "id": "52517278414438",
        "copy_key": "hh",
    },
    {
        "name": "4. Conversion Lookalikes (LAL 1% Purchase & High LTV)",
        "id": "52517278420438",
        "copy_key": "bs",
    },
    {
        "name": "5. Retargeting (Visitors, Video Viewers & Klaviyo 90d)",
        "id": "52517278426638",
        "copy_key": "bs",
    },
]

# The remaining 5 creative photo sets to add
REMAINING_CREATIVE_PHOTO_SETS = [
    ("1-25", "0aa0f1ad2a0be163a03d5052893b6ea7"),
    ("3-7", "f1c973b5c5bea29b53f8053844f88dd0"),
    ("1-31", "21f44be7164d03845e8f1cad9a418a0e"),
    ("1-53", "66e08343b4ac77c401892eb66f78b3f0"),
    ("3-2", "21cdc04393868346bbd8274f4739ef82"),
]


def parse_meta_copy_blocks() -> dict:
    brief_text = Path("launches/ecb/brief.txt").read_text()
    lines = [l.strip() for l in brief_text.split("\n") if l.strip()]

    def extract(start, end, max_b=5, max_t=5, max_d=5):
        bodies = []
        titles = []
        descs = []
        for l in lines[start:end]:
            if not l.startswith("*"):
                continue
            clean = l.replace("*", "").strip()
            if not clean:
                continue
            if len(clean) > 80:
                bodies.append({"text": clean})
            elif len(clean) <= 30 and not clean.endswith("."):
                titles.append({"text": clean})
            elif clean.endswith(".") or len(clean) <= 60:
                descs.append({"text": clean})
        return bodies[:max_b], titles[:max_t], descs[:max_d]

    b1, t1, d1 = extract(640, 661)
    b2, t2, d2 = extract(666, 687)
    b3, t3, d3 = extract(692, 709)
    b4, t4, d4 = extract(714, 735)

    return {
        "hp": (b1, t1, d1, "https://eatcleanbro.com/collections/high-protein"),
        "pro": (b2, t2, d2, "https://eatcleanbro.com/collections/best-sellers"),
        "hh": (b3, t3, d3, "https://eatcleanbro.com/"),
        "bs": (b4, t4, d4, "https://eatcleanbro.com/collections/best-sellers"),
    }


def create_asset_feed_creative(act: str, token: str, name: str, img_hash: str, bodies: list, titles: list, descs: list, url: str) -> str:
    payload = {
        "name": name,
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "link_data": {
                "link": url,
                "caption": "eatcleanbro.com",
                "image_hash": img_hash,
                "attachment_style": "link",
                "call_to_action": {"type": "SHOP_NOW"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": bodies,
            "titles": titles,
            "descriptions": descs,
        },
    }
    # Wait to avoid rate limits
    time.sleep(1)
    res = graph("POST", f"act_{act}/adcreatives", token, payload)
    return res["id"]


def main():
    token = load_token()
    print(f"=== ADDING REMAINING 5 ADS PER ADSET TO ECB META CAMPAIGN {CAMP_ID} ===")

    copy_data = parse_meta_copy_blocks()
    created_ads = []
    creative_cache = {}

    for adset in ADSETS:
        as_id = adset["id"]
        as_name = adset["name"]
        copy_key = adset["copy_key"]
        print(f"\nProcessing Ad Set: {as_name} ({as_id})...")

        bodies, titles, descs, lp_url = copy_data[copy_key]

        for label, img_hash in REMAINING_CREATIVE_PHOTO_SETS:
            cache_key = (copy_key, img_hash)
            if cache_key not in creative_cache:
                cr_name = f"Busy Season — {as_name[:15]} — {label} ({date.today().isoformat()})"
                cr_id = create_asset_feed_creative(ACT, token, cr_name, img_hash, bodies, titles, descs, lp_url)
                creative_cache[cache_key] = cr_id
                print(f"  -> Created Creative '{cr_name}': ID {cr_id}")
            else:
                cr_id = creative_cache[cache_key]

            ad_name = f"Ad {label} — {as_name[:25]}"
            ad_payload = {
                "name": ad_name,
                "adset_id": as_id,
                "creative": {"creative_id": cr_id},
                "status": "PAUSED",
            }
            time.sleep(1)
            ad_res = graph("POST", f"act_{ACT}/ads", token, ad_payload)
            print(f"     Created Ad: {ad_res['id']} ('{ad_name}') [PAUSED]")
            created_ads.append({
                "ad_id": ad_res["id"],
                "name": ad_name,
                "adset_id": as_id,
                "creative_id": cr_id,
            })

    print(f"\nSUCCESS! Created {len(created_ads)} additional ads.")

    # Update receipt
    receipt_file = Path("launches/ecb/meta_live_result.json")
    if receipt_file.exists():
        data = json.loads(receipt_file.read_text())
        data["total_ads_created"] = data.get("total_ads_created", 25) + len(created_ads)
        data.setdefault("ads", []).extend(created_ads)
        receipt_file.write_text(json.dumps(data, indent=2) + "\n")
        print(f"Updated {receipt_file} (Total ads: {data['total_ads_created']})")

    run_log = RUNS / f"{date.today().isoformat()}-ecb-meta-all-10-creatives.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Eat Clean Bro Meta 10 Ads per Ad Set\n\n"
        f"- Account: `act_{ACT}`\n"
        f"- Campaign: `{CAMP_ID}` (AS | ECB | Meta | Purchase | Busy Season)\n"
        f"- Status: PAUSED\n"
        f"- Creatives from B2B26 LAL Ad Set included: `1-36`, `1-25`, `1-41`, `1-32`, `3-1`, `3-7`, `1-31`, `1-53`, `3-6`, `3-2`\n"
        f"- Total Ad Sets: {len(ADSETS)}\n"
        f"- Ads per Ad Set: 10\n"
        f"- Total Ads Created: 50\n"
        f"- Confirmed: Mitchell Clarke\n\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
