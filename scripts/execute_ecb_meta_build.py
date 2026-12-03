#!/usr/bin/env python3
"""
Execute Eat Clean Bro Meta Campaign Build:
Account: Eat Clean Bro (act_10100936830635952)
Campaign: AS | ECB | Meta | Purchase | Busy Season
Objective: OUTCOME_SALES | Optimization: Purchases (Pixel 562682097266394, PURCHASE event)
Budget: $50.00/day CBO
Status: PAUSED
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS
from meta_api import act_digits, graph, load_token

ACT = act_digits("act_10100936830635952")
PAGE_ID = "503918629684295"
IG_ID = "17841400823656381"
PIXEL_ID = "562682097266394"

# 7 Delivery States
REGIONS_7_STATES = [
    {"key": "3849", "name": "Connecticut", "country": "US"},
    {"key": "3852", "name": "Florida", "country": "US"},
    {"key": "3853", "name": "Georgia", "country": "US"},
    {"key": "3864", "name": "Massachusetts", "country": "US"},
    {"key": "3873", "name": "New Jersey", "country": "US"},
    {"key": "3875", "name": "New York", "country": "US"},
    {"key": "3881", "name": "Pennsylvania", "country": "US"},
]

# Excluded Purchaser Audiences
EXCLUDED_PURCHASERS = [
    {"id": "6550006214834"},  # Purchase_14D_Shopping
    {"id": "6550006205034"},  # Purchase_14D_Pixel
    {"id": "6571211914834"},  # Shopify Audiences - Existing Customers Plus
]

# Lookalike Audiences for LAL Ad Set
LAL_AUDIENCES = [
    {"id": "6564975976834"},  # Lookalike (US, 1%) - AS | Purchase | 60d
    {"id": "6529505797234"},  # Lookalike (US, 1%) - Proxima - High LTV Shoppers
]

# Retargeting Audiences for RT Ad Set
RT_AUDIENCES = [
    {"id": "6532495266234"},  # 30Day - Visitor
    {"id": "6992500907034"},  # Locations Page Visitors | 30d
    {"id": "6630340765234"},  # AS | Video Completions | NC25 | 75%
    {"id": "6848593251234"},  # ST // Klaviyo // 90 Day Engaged
]

# Verified Active Interest IDs
INTERESTS_HP = [
    {"id": "6003277229371"},  # Physical fitness
    {"id": "6003473077165"},  # Weight training
    {"id": "6003648059946"},  # Bodybuilding
    {"id": "6002933862573"},  # Human nutrition
]

INTERESTS_PRO = [
    {"id": "6003398056603"},  # Fast casual restaurants
    {"id": "6003659420716"},  # Cooking
    {"id": "6002933862573"},  # Human nutrition
]

INTERESTS_HH = [
    {"id": "6003277229371"},  # Physical fitness
    {"id": "6003659420716"},  # Cooking
    {"id": "6003398056603"},  # Fast casual restaurants
    {"id": "6002933862573"},  # Human nutrition
]

# 10 Creative Photo Hashes from b2b26
CREATIVE_PHOTO_HASHES = [
    ("1-32", "113d18dbc0b85d51e50de6b87ec4e9c8"),
    ("1-36", "a0168cba43485dce6cc00f7963844e40"),
    ("3-1", "85254f984f3c22777ecbb7c012eb257c"),
    ("3-6", "45418a9a5c0cc0e150bd8094b07d813a"),
    ("1-41", "40501fb4fb9e875f3b8ab3bff2819e2a"),
    ("1-25", "0aa0f1ad2a0be163a03d5052893b6ea7"),
    ("3-7", "f1c973b5c5bea29b53f8053844f88dd0"),
    ("1-31", "21f44be7164d03845e8f1cad9a418a0e"),
    ("3-2", "21cdc04393868346bbd8274f4739ef82"),
    ("1-53", "66e08343b4ac77c401892eb66f78b3f0"),
]


def parse_meta_copy_blocks() -> dict:
    brief_text = Path("launches/ecb/brief.txt").read_text()
    lines = [l.strip() for l in brief_text.split("\n") if l.strip()]

    # Ranges in brief:
    # 1. High-Protein: lines 640 to 660
    # 2. Time-Starved: lines 666 to 686
    # 3. Active Households: lines 692 to 708
    # 4. Best Sellers: lines 714 to 734
    def extract(start, end, max_b=5, max_t=5, max_d=5):
        bodies = []
        titles = []
        descs = []
        mode = "body"
        for l in lines[start:end]:
            if not l.startswith("*"):
                continue
            clean = l.replace("*", "").strip()
            if not clean:
                continue
            # Categorize by length and punctuation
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
    print(f"=== EXECUTING ECB META CAMPAIGN BUILD IN act_{ACT} ===")

    # 1. Create Campaign (PAUSED, $50/day CBO, OUTCOME_SALES)
    camp_payload = {
        "name": "AS | ECB | Meta | Purchase | Busy Season",
        "objective": "OUTCOME_SALES",
        "status": "PAUSED",
        "special_ad_categories": [],
        "buying_type": "AUCTION",
        "daily_budget": 5000,  # $50.00/day CBO
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
    }
    camp = graph("POST", f"act_{ACT}/campaigns", token, camp_payload)
    camp_id = camp["id"]
    print(f"Created Campaign: {camp_id} ('{camp_payload['name']}', $50/day CBO, PAUSED)")

    copy_data = parse_meta_copy_blocks()

    # 2. Ad Sets definitions
    promoted = {"pixel_id": PIXEL_ID, "custom_event_type": "PURCHASE"}
    adset_defs = [
        {
            "name": "1. High-Protein Achievers (Interests)",
            "targeting": {
                "geo_locations": {"regions": REGIONS_7_STATES, "location_types": ["home", "recent"]},
                "age_min": 25,
                "age_max": 54,
                "flexible_spec": [{"interests": INTERESTS_HP}],
                "excluded_custom_audiences": EXCLUDED_PURCHASERS,
                "targeting_automation": {"advantage_audience": 0},
            },
            "copy_key": "hp",
        },
        {
            "name": "2. Time-Starved Professionals (Interests)",
            "targeting": {
                "geo_locations": {"regions": REGIONS_7_STATES, "location_types": ["home", "recent"]},
                "age_min": 25,
                "age_max": 54,
                "flexible_spec": [{"interests": INTERESTS_PRO}],
                "excluded_custom_audiences": EXCLUDED_PURCHASERS,
                "targeting_automation": {"advantage_audience": 0},
            },
            "copy_key": "pro",
        },
        {
            "name": "3. Active Health-Conscious Households (Interests)",
            "targeting": {
                "geo_locations": {"regions": REGIONS_7_STATES, "location_types": ["home", "recent"]},
                "age_min": 25,
                "age_max": 54,
                "flexible_spec": [{"interests": INTERESTS_HH}],
                "excluded_custom_audiences": EXCLUDED_PURCHASERS,
                "targeting_automation": {"advantage_audience": 0},
            },
            "copy_key": "hh",
        },
        {
            "name": "4. Conversion Lookalikes (LAL 1% Purchase & High LTV)",
            "targeting": {
                "geo_locations": {"regions": REGIONS_7_STATES, "location_types": ["home", "recent"]},
                "age_min": 25,
                "age_max": 54,
                "custom_audiences": LAL_AUDIENCES,
                "excluded_custom_audiences": EXCLUDED_PURCHASERS,
                "targeting_automation": {"advantage_audience": 0},
            },
            "copy_key": "bs",
        },
        {
            "name": "5. Retargeting (Visitors, Video Viewers & Klaviyo 90d)",
            "targeting": {
                "geo_locations": {"regions": REGIONS_7_STATES, "location_types": ["home", "recent"]},
                "age_min": 25,
                "age_max": 54,
                "custom_audiences": RT_AUDIENCES,
                "excluded_custom_audiences": EXCLUDED_PURCHASERS,
                "targeting_automation": {"advantage_audience": 0},
            },
            "copy_key": "bs",
        },
    ]

    created_adsets = []
    total_ads = 0

    # Cache created creatives so we don't recreate for same segment
    creative_cache = {}

    for adset_spec in adset_defs:
        print(f"\nCreating Ad Set: {adset_spec['name']}...")
        as_payload = {
            "name": adset_spec["name"],
            "campaign_id": camp_id,
            "status": "PAUSED",
            "billing_event": "IMPRESSIONS",
            "optimization_goal": "OFFSITE_CONVERSIONS",
            "destination_type": "WEBSITE",
            "promoted_object": promoted,
            "targeting": adset_spec["targeting"],
        }
        as_res = graph("POST", f"act_{ACT}/adsets", token, as_payload)
        as_id = as_res["id"]
        print(f" -> Ad Set created: {as_id}")

        # Get copy and LP for this ad set
        bodies, titles, descs, lp_url = copy_data[adset_spec["copy_key"]]

        # Create ads for each creative photo set (top 5 creative photo sets per ad set)
        for label, img_hash in CREATIVE_PHOTO_HASHES[:5]:
            cache_key = (adset_spec["copy_key"], img_hash)
            if cache_key not in creative_cache:
                cr_name = f"Busy Season — {adset_spec['name'][:15]} — {label} ({date.today().isoformat()})"
                cr_id = create_asset_feed_creative(ACT, token, cr_name, img_hash, bodies, titles, descs, lp_url)
                creative_cache[cache_key] = cr_id
            else:
                cr_id = creative_cache[cache_key]

            ad_payload = {
                "name": f"Ad {label} — {adset_spec['name'][:25]}",
                "adset_id": as_id,
                "creative": {"creative_id": cr_id},
                "status": "PAUSED",
            }
            ad_res = graph("POST", f"act_{ACT}/ads", token, ad_payload)
            total_ads += 1
            print(f"   - Created Ad: {ad_res['id']} ('{ad_payload['name']}')")

        created_adsets.append({"name": adset_spec["name"], "id": as_id})

    receipt = {
        "date": date.today().isoformat(),
        "account_id": ACT,
        "campaign_id": camp_id,
        "campaign_name": camp_payload["name"],
        "daily_budget": 50.0,
        "objective": "OUTCOME_SALES",
        "optimization_goal": "OFFSITE_CONVERSIONS / PURCHASE",
        "pixel_id": PIXEL_ID,
        "status": "PAUSED",
        "adsets": created_adsets,
        "total_ads_created": total_ads,
    }

    out_file = Path("launches/ecb/meta_live_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-ecb-meta-live.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Eat Clean Bro Meta Live Build\n\n"
        f"- Account: `act_{ACT}`\n"
        f"- Campaign: `{camp_id}` (`{camp_payload['name']}`)\n"
        f"- Status: PAUSED\n"
        f"- Daily Budget: $50.00/day CBO\n"
        f"- Objective: OUTCOME_SALES (Purchase Optimization on Pixel `{PIXEL_ID}`)\n"
        f"- Total Ad Sets: {len(created_adsets)}\n"
        f"- Total Ads Created: {total_ads}\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
