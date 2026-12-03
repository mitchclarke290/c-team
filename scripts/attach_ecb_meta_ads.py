#!/usr/bin/env python3
"""
Attach Ads and Creatives to the 5 staged Ad Sets in Eat Clean Bro Meta Campaign:
Campaign: 52517278312638 (AS | ECB | Meta | Purchase | Busy Season)
Account: act_10100936830635952
Status: PAUSED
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

# 5 photo sets from b2b26
CREATIVE_PHOTO_SETS = [
    ("1-32", "113d18dbc0b85d51e50de6b87ec4e9c8"),
    ("1-36", "a0168cba43485dce6cc00f7963844e40"),
    ("3-1", "85254f984f3c22777ecbb7c012eb257c"),
    ("3-6", "45418a9a5c0cc0e150bd8094b07d813a"),
    ("1-41", "40501fb4fb9e875f3b8ab3bff2819e2a"),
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
    res = graph("POST", f"act_{act}/adcreatives", token, payload)
    return res["id"]


def main():
    token = load_token()
    print(f"=== ATTACHING ADS TO ECB META CAMPAIGN {CAMP_ID} IN act_{ACT} ===")

    copy_data = parse_meta_copy_blocks()
    created_ads = []
    creative_cache = {}

    for adset in ADSETS:
        as_id = adset["id"]
        as_name = adset["name"]
        copy_key = adset["copy_key"]
        print(f"\nProcessing Ad Set: {as_name} ({as_id})...")

        bodies, titles, descs, lp_url = copy_data[copy_key]

        for label, img_hash in CREATIVE_PHOTO_SETS:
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
            ad_res = graph("POST", f"act_{ACT}/ads", token, ad_payload)
            print(f"     Created Ad: {ad_res['id']} ('{ad_name}') [PAUSED]")
            created_ads.append({
                "ad_id": ad_res["id"],
                "name": ad_name,
                "adset_id": as_id,
                "creative_id": cr_id,
            })
            time.sleep(1)

    print(f"\nSUCCESS! Created {len(created_ads)} ads across {len(ADSETS)} ad sets.")

    receipt = {
        "date": date.today().isoformat(),
        "account_id": ACT,
        "campaign_id": CAMP_ID,
        "campaign_name": "AS | ECB | Meta | Purchase | Busy Season",
        "status": "PAUSED",
        "adsets_count": len(ADSETS),
        "total_ads_created": len(created_ads),
        "ads": created_ads,
    }

    out_file = Path("launches/ecb/meta_live_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"WROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-ecb-meta-live.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Eat Clean Bro Meta Live Build\n\n"
        f"- Account: `act_{ACT}`\n"
        f"- Campaign: `{CAMP_ID}` (AS | ECB | Meta | Purchase | Busy Season)\n"
        f"- Status: PAUSED\n"
        f"- Daily Budget: $50.00/day CBO\n"
        f"- Total Ad Sets: {len(ADSETS)}\n"
        f"- Total Ads Created: {len(created_ads)}\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
