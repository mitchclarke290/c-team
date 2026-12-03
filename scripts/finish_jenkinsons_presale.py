#!/usr/bin/env python3
import json
import sys
import time
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, load_token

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

CUSTOM_AUD_ID = "52625671821514"

CREATIVES = {
    "gen_static": "1113706118153635",
    "vip_static": "2052908522089374",
    "video": "2013060530099892",
}

CAMP1_ID = "52625672357114"

def make_call(method, url, token, payload=None):
    time.sleep(1.2) # Avoid rate limits
    headers = {"Authorization": f"Bearer {token}"}
    if method == "POST":
        r = requests.post(url, headers=headers, json=payload, timeout=60)
    else:
        r = requests.get(url, headers=headers, timeout=60)
    res = r.json()
    if "error" in res:
        print(f"API Error ({r.status_code}): {res}")
        if res["error"].get("code") == 17:
            print("Rate limit encountered, sleeping 60s...")
            time.sleep(60)
            return make_call(method, url, token, payload)
        sys.exit(1)
    return res

def main():
    token = load_token()
    print("Building Ad Sets and Ads for Jenkinson's Holiday Sale...")

    adsets_def = [
        {
            "name": "1. Previous Holiday Sale Customers (4.3k List)",
            "targeting": {
                "custom_audiences": [{"id": CUSTOM_AUD_ID}],
                "geo_locations": {"countries": ["US"]},
                "targeting_automation": {"advantage_audience": 0},
            },
        },
        {
            "name": "2. Digital Retargeting (Website Visitors & Social Engagers)",
            "targeting": {
                "custom_audiences": [{"id": a["id"]} for a in AUDIENCES_RETARGETING],
                "geo_locations": {"countries": ["US"]},
                "targeting_automation": {"advantage_audience": 0},
            },
        },
        {
            "name": "3. Local Prospecting (20mi Radius PPB)",
            "targeting": {
                "geo_locations": {"custom_locations": LOC_PPB_20MI},
                "age_min": 18,
                "age_max": 65,
                "targeting_automation": {"advantage_audience": 0},
            },
        },
    ]

    ads_to_create = [
        ("General Holiday Sale — Static", CREATIVES["gen_static"]),
        ("VIP Voucher Giveaway — Static", CREATIVES["vip_static"]),
        ("Holiday Sale Video", CREATIVES["video"]),
    ]

    # --- CAMPAIGN 1: Pre-Sale LPV ---
    print(f"\n--- Setting up Campaign 1 (Pre-Sale LPV: {CAMP1_ID}) ---")
    camp1_adsets = []
    camp1_ads = []

    for adset_info in adsets_def:
        payload = {
            "campaign_id": CAMP1_ID,
            "name": adset_info["name"],
            "status": "ACTIVE",
            "billing_event": "IMPRESSIONS",
            "optimization_goal": "LANDING_PAGE_VIEWS",
            "destination_type": "WEBSITE",
            "targeting": adset_info["targeting"],
            "end_time": "2026-11-26T23:59:59-0500",
        }
        res_as = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/adsets", token, payload)
        as_id = res_as["id"]
        camp1_adsets.append({"id": as_id, "name": adset_info["name"]})
        print(f"Created Ad Set: {adset_info['name']} -> {as_id}")

        for ad_name, cr_id in ads_to_create:
            ad_payload = {
                "name": ad_name,
                "adset_id": as_id,
                "creative": {"creative_id": cr_id},
                "status": "ACTIVE",
            }
            res_ad = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/ads", token, ad_payload)
            camp1_ads.append({"id": res_ad["id"], "name": ad_name, "adset_id": as_id})
            print(f"  -> Created Ad: {ad_name} ({res_ad['id']})")

    # --- CAMPAIGN 2: Black Friday Live Swap - Purchases (PAUSED) ---
    print("\n--- Setting up Campaign 2 (Black Friday Live - Purchases) ---")
    camp2_payload = {
        "name": "AS | Jenkinson's | Meta | Holiday Sale Live - Purchases",
        "objective": "OUTCOME_SALES",
        "status": "PAUSED",
        "special_ad_categories": [],
        "daily_budget": 4000,
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
    }
    res_c2 = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/campaigns", token, camp2_payload)
    camp2_id = res_c2["id"]
    print(f"Created Campaign 2 ID: {camp2_id}")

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
        res_as2 = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/adsets", token, payload)
        as2_id = res_as2["id"]
        camp2_adsets.append({"id": as2_id, "name": adset_info["name"]})
        print(f"Created Camp 2 Ad Set: {adset_info['name']} -> {as2_id}")

        for ad_name, cr_id in ads_to_create:
            ad_payload = {
                "name": ad_name,
                "adset_id": as2_id,
                "creative": {"creative_id": cr_id},
                "status": "ACTIVE",
            }
            res_ad2 = make_call("POST", f"https://graph.facebook.com/v23.0/act_{ACT}/ads", token, ad_payload)
            camp2_ads.append({"id": res_ad2["id"], "name": ad_name, "adset_id": as2_id})
            print(f"  -> Created Camp 2 Ad: {ad_name} ({res_ad2['id']})")

    receipt = {
        "date": "2026-11-20",
        "ad_account_id": f"act_{ACT}",
        "pre_sale_campaign": {
            "id": CAMP1_ID,
            "name": "AS | Jenkinson's | Meta | Holiday Sale Pre-Sale",
            "status": "PAUSED",
            "daily_budget": "$40.00",
            "adsets": camp1_adsets,
            "ads": camp1_ads,
        },
        "live_purchases_campaign": {
            "id": camp2_id,
            "name": "AS | Jenkinson's | Meta | Holiday Sale Live - Purchases",
            "status": "PAUSED",
            "daily_budget": "$40.00",
            "adsets": camp2_adsets,
            "ads": camp2_ads,
        },
        "creatives": CREATIVES,
        "custom_audience_id": CUSTOM_AUD_ID,
    }

    out_path = Path("launches/jenkinsons-holiday-sale-presale/result.json")
    out_path.write_text(json.dumps(receipt, indent=2))
    print(f"\nAll builds complete! Receipt written to {out_path}")

if __name__ == "__main__":
    main()
