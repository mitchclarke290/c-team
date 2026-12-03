#!/usr/bin/env python3
"""
Execute Auto Image Meta Campaign Build across all 3 accounts:
- act_1219422206571286 (Sea Girt) -> New Campaign: AS | AIS | Leads | RS | Sea Girt ($40/day, PAUSED)
- act_792421050533636 (Tinton Falls) -> New Campaign: AS | AIS | Leads | RS | Tinton Falls ($40/day, PAUSED)
- act_2028558907792338 (All Other) -> Add ad to pre-existing campaigns:
    - Brick: 120252031535490502
    - Egg Harbor: 120252031481280502
    - East Brunswick: 120252028844110502
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gads_client import RUNS
from meta_api import act_digits, graph, load_token

PAGE_ID = "323165047835920"
PIXEL_ID = "823053768707683"

VIDEOS = {
    "sg": "3180057905670333",
    "tf": "1426869956198567",
    "all": "1782451409656415",
}

# Geo locations (7-mile radius)
LOC_SG = [{"latitude": 40.1340, "longitude": -74.0415, "radius": 7.0, "distance_unit": "mile"}]  # 519 Washington Blvd, Sea Girt
LOC_TF = [{"latitude": 40.2923, "longitude": -74.0837, "radius": 7.0, "distance_unit": "mile"}]  # 101 Stavbro Ln, Tinton Falls

# Landing pages
LP_SG = "http://quote.autoimage.com/rs-free-quote-sea-girt"
LP_TF = "http://quote.autoimage.com/rs-free-quote-tinton-falls"
LP_BRICK = "https://quote.autoimage.com/rs-free-quote-bricktown"
LP_EH = "https://eggharbor.autoimage.com/rs-free-quote-eggharbor"
LP_EB = "https://quote.autoimage.com/rs-free-quote-brunswick1"


def get_copy_for_location(loc_name: str) -> tuple[list[dict], list[dict], list[dict]]:
    bodies = [
        {
            "text": (
                f"Never freeze in your car on winter mornings again. Auto Image installs professional "
                f"remote car starters right here in {loc_name} so you can step into a warm, fully defrosted vehicle."
            )
        },
        {
            "text": (
                f"Start your engine, turn on heated seats, and clear icy windshields from the warmth of your home. "
                f"Serving {loc_name} drivers with professional remote starter installation since 1987."
            )
        },
        {
            "text": (
                f"Tired of scraping ice before work? Control your vehicle from your factory key fob or smartphone. "
                f"Visit Auto Image in {loc_name} for clean, factory-grade remote start installs."
            )
        },
        {
            "text": (
                f"Cold New Jersey mornings are right around the corner. Get your vehicle winter-ready at "
                f"Auto Image in {loc_name} with long-range Compustar and DroneMobile remote starters."
            )
        },
        {
            "text": (
                f"Enjoy the luxury of a pre-warmed cabin and defrosted windows every single morning. "
                f"Professional remote car starter installation available now at Auto Image in {loc_name}."
            )
        },
    ]

    titles = [
        {"text": f"Warm Car Every Morning | {loc_name}"},
        {"text": f"{loc_name} Remote Start Installs"},
        {"text": "Defrost Your Car From Inside"},
        {"text": "Start Your Car From Your Phone"},
        {"text": "Factory Key Fob Integration"},
    ]

    descs = [
        {"text": "Serving NJ vehicle owners since 1987."},
        {"text": "Clean, factory-grade wiring & warranty."},
        {"text": "Get your instant free online quote today."},
    ]

    return bodies, titles, descs


def build_video_creative(act: str, token: str, loc_name: str, vid_id: str, lp_url: str) -> str:
    bodies, titles, descs = get_copy_for_location(loc_name)
    vid_info = graph("GET", f"{vid_id}?fields=picture", token)
    thumb_url = vid_info.get("picture")
    payload = {
        "name": f"RS Video Ad — {loc_name}",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "video_data": {
                "video_id": vid_id,
                "image_url": thumb_url,
                "call_to_action": {
                    "type": "LEARN_MORE",
                    "value": {"link": lp_url},
                },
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
    created = {}

    print("=== EXECUTING AUTO IMAGE META LIVE BUILDS (PAUSED) ===")

    # 1. Sea Girt (act_1219422206571286)
    act_sg = act_digits("act_1219422206571286")
    print(f"\n1. Building Sea Girt in act_{act_sg}...")
    camp_sg = graph("POST", f"act_{act_sg}/campaigns", token, {
        "name": "AS | AIS | Leads | RS | Sea Girt",
        "objective": "OUTCOME_TRAFFIC",
        "status": "PAUSED",
        "special_ad_categories": [],
        "buying_type": "AUCTION",
        "is_adset_budget_sharing_enabled": False,
    })
    camp_sg_id = camp_sg["id"]
    created["sea_girt_campaign"] = camp_sg_id
    print(f" -> Campaign created: {camp_sg_id}")

    as_sg = graph("POST", f"act_{act_sg}/adsets", token, {
        "name": "Sea Girt | 7mi Radius | $40/day",
        "campaign_id": camp_sg_id,
        "status": "PAUSED",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "LANDING_PAGE_VIEWS",
        "destination_type": "WEBSITE",
        "daily_budget": 4000,  # $40/day
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
        "targeting": {
            "geo_locations": {"custom_locations": LOC_SG},
            "age_min": 25,
            "age_max": 65,
            "targeting_automation": {"advantage_audience": 0},
        },
    })
    as_sg_id = as_sg["id"]
    created["sea_girt_adset"] = as_sg_id
    print(f" -> Ad Set created: {as_sg_id}")

    cr_sg_id = build_video_creative(act_sg, token, "Sea Girt", VIDEOS["sg"], LP_SG)
    created["sea_girt_creative"] = cr_sg_id
    print(f" -> Creative created: {cr_sg_id}")

    ad_sg = graph("POST", f"act_{act_sg}/ads", token, {
        "name": "AI Video 1 — Sea Girt RS",
        "adset_id": as_sg_id,
        "creative": {"creative_id": cr_sg_id},
        "status": "PAUSED",
    })
    created["sea_girt_ad"] = ad_sg["id"]
    print(f" -> Ad created: {ad_sg['id']}")

    # 2. Tinton Falls (act_792421050533636)
    act_tf = act_digits("act_792421050533636")
    print(f"\n2. Building Tinton Falls in act_{act_tf}...")
    camp_tf = graph("POST", f"act_{act_tf}/campaigns", token, {
        "name": "AS | AIS | Leads | RS | Tinton Falls",
        "objective": "OUTCOME_TRAFFIC",
        "status": "PAUSED",
        "special_ad_categories": [],
        "buying_type": "AUCTION",
        "is_adset_budget_sharing_enabled": False,
    })
    camp_tf_id = camp_tf["id"]
    created["tinton_campaign"] = camp_tf_id
    print(f" -> Campaign created: {camp_tf_id}")

    as_tf = graph("POST", f"act_{act_tf}/adsets", token, {
        "name": "Tinton Falls | 7mi Radius | $40/day",
        "campaign_id": camp_tf_id,
        "status": "PAUSED",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "LANDING_PAGE_VIEWS",
        "destination_type": "WEBSITE",
        "daily_budget": 4000,  # $40/day
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
        "targeting": {
            "geo_locations": {"custom_locations": LOC_TF},
            "age_min": 25,
            "age_max": 65,
            "targeting_automation": {"advantage_audience": 0},
        },
    })
    as_tf_id = as_tf["id"]
    created["tinton_adset"] = as_tf_id
    print(f" -> Ad Set created: {as_tf_id}")

    cr_tf_id = build_video_creative(act_tf, token, "Tinton Falls", VIDEOS["tf"], LP_TF)
    created["tinton_creative"] = cr_tf_id
    print(f" -> Creative created: {cr_tf_id}")

    ad_tf = graph("POST", f"act_{act_tf}/ads", token, {
        "name": "AI Video 1 — Tinton Falls RS",
        "adset_id": as_tf_id,
        "creative": {"creative_id": cr_tf_id},
        "status": "PAUSED",
    })
    created["tinton_ad"] = ad_tf["id"]
    print(f" -> Ad created: {ad_tf['id']}")

    # 3. All Other Locations (act_2028558907792338) - Add ad to 3 existing campaigns
    act_all = act_digits("act_2028558907792338")
    print(f"\n3. Adding ad to pre-existing campaigns in act_{act_all}...")
    existing_camps = [
        ("Brick", "120252031535490502", LP_BRICK),
        ("Egg Harbor", "120252031481280502", LP_EH),
        ("East Brunswick", "120252028844110502", LP_EB),
    ]
    created["existing_campaign_ads"] = []

    for loc, cid, lp in existing_camps:
        # Find active/first adset in this campaign
        as_list = graph("GET", f"{cid}/adsets?fields=id,name&limit=1", token).get("data", [])
        if not as_list:
            print(f" -> Error: No adset found in campaign {cid} ({loc})")
            continue
        target_as_id = as_list[0]["id"]
        cr_id = build_video_creative(act_all, token, loc, VIDEOS["all"], lp)
        new_ad = graph("POST", f"act_{act_all}/ads", token, {
            "name": f"AI Video 1 — {loc} RS (2026 Refresh)",
            "adset_id": target_as_id,
            "creative": {"creative_id": cr_id},
            "status": "PAUSED",
        })
        print(f" -> Added ad to {loc} ({cid}) in AdSet {target_as_id}: Ad ID {new_ad['id']}")
        created["existing_campaign_ads"].append({
            "location": loc,
            "campaign_id": cid,
            "adset_id": target_as_id,
            "creative_id": cr_id,
            "ad_id": new_ad["id"],
        })

    receipt_path = Path("launches/auto-image-remote-start/meta_live_result.json")
    receipt_path.write_text(json.dumps(created, indent=2) + "\n")
    print(f"\nWROTE {receipt_path}")

    # Write run log
    today = date.today().isoformat()
    log_path = RUNS / f"{today}-auto-image-meta-live-build.md"
    log_path.write_text(
        f"# {today} Auto Image Meta Live Build\n\n"
        f"- Status: PAUSED\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(created, indent=2)}\n```\n"
    )
    print(f"WROTE {log_path}")


if __name__ == "__main__":
    main()
