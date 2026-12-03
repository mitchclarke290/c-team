#!/usr/bin/env python3
"""
Remake Sea Girt and Tinton Falls Meta campaigns to optimize for Leads:
- Delete previous Traffic/LP view campaigns
- Create new campaigns with OUTCOME_LEADS, OFFSITE_CONVERSIONS, and pixel LEAD event
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, graph, load_token

PAGE_ID = "323165047835920"
PIXEL_ID = "823053768707683"

OLD_CAMPS = [
    ("act_1219422206571286", "120250830572590507"),
    ("act_792421050533636", "120251578544480223"),
]

VIDEOS = {
    "sg": "3180057905670333",
    "tf": "1426869956198567",
}

LOC_SG = [{"latitude": 40.1340, "longitude": -74.0415, "radius": 7.0, "distance_unit": "mile"}]
LOC_TF = [{"latitude": 40.2923, "longitude": -74.0837, "radius": 7.0, "distance_unit": "mile"}]

LP_SG = "http://quote.autoimage.com/rs-free-quote-sea-girt"
LP_TF = "http://quote.autoimage.com/rs-free-quote-tinton-falls"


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
        "name": f"RS Leads Video Ad — {loc_name}",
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

    print("=== REMAKING AUTO IMAGE SEA GIRT & TINTON FALLS TO LEADS OPTIMIZATION ===")

    # 1. Delete previous campaigns
    print("\n1. Deleting previous Traffic campaigns...")
    for act_str, cid in OLD_CAMPS:
        try:
            del_res = graph("DELETE", cid, token)
            print(f" - Deleted old campaign {cid} from {act_str}: {del_res}")
        except Exception as e:
            print(f" - Note deleting {cid}: {e}")

    # 2. Sea Girt (act_1219422206571286) -> LEADS
    act_sg = act_digits("act_1219422206571286")
    print(f"\n2. Rebuilding Sea Girt in act_{act_sg} (OUTCOME_LEADS)...")
    camp_sg = graph("POST", f"act_{act_sg}/campaigns", token, {
        "name": "AS | AIS | Leads | RS | Sea Girt",
        "objective": "OUTCOME_LEADS",
        "status": "PAUSED",
        "special_ad_categories": [],
        "buying_type": "AUCTION",
        "is_adset_budget_sharing_enabled": False,
    })
    camp_sg_id = camp_sg["id"]
    created["sea_girt_campaign"] = camp_sg_id
    print(f" -> Created Campaign: {camp_sg_id}")

    as_sg = graph("POST", f"act_{act_sg}/adsets", token, {
        "name": "Sea Girt | 7mi Radius | $40/day | Leads",
        "campaign_id": camp_sg_id,
        "status": "PAUSED",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted_object": {
            "pixel_id": PIXEL_ID,
            "custom_event_type": "LEAD",
        },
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
    print(f" -> Created Ad Set: {as_sg_id} (Optimization: OFFSITE_CONVERSIONS / LEAD)")

    cr_sg_id = build_video_creative(act_sg, token, "Sea Girt", VIDEOS["sg"], LP_SG)
    created["sea_girt_creative"] = cr_sg_id
    print(f" -> Created Creative: {cr_sg_id}")

    ad_sg = graph("POST", f"act_{act_sg}/ads", token, {
        "name": "AI Video 1 — Sea Girt RS (Leads)",
        "adset_id": as_sg_id,
        "creative": {"creative_id": cr_sg_id},
        "status": "PAUSED",
    })
    created["sea_girt_ad"] = ad_sg["id"]
    print(f" -> Created Ad: {ad_sg['id']} (PAUSED)")

    # 3. Tinton Falls (act_792421050533636) -> LEADS
    act_tf = act_digits("act_792421050533636")
    print(f"\n3. Rebuilding Tinton Falls in act_{act_tf} (OUTCOME_LEADS)...")
    camp_tf = graph("POST", f"act_{act_tf}/campaigns", token, {
        "name": "AS | AIS | Leads | RS | Tinton Falls",
        "objective": "OUTCOME_LEADS",
        "status": "PAUSED",
        "special_ad_categories": [],
        "buying_type": "AUCTION",
        "is_adset_budget_sharing_enabled": False,
    })
    camp_tf_id = camp_tf["id"]
    created["tinton_campaign"] = camp_tf_id
    print(f" -> Created Campaign: {camp_tf_id}")

    as_tf = graph("POST", f"act_{act_tf}/adsets", token, {
        "name": "Tinton Falls | 7mi Radius | $40/day | Leads",
        "campaign_id": camp_tf_id,
        "status": "PAUSED",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted_object": {
            "pixel_id": PIXEL_ID,
            "custom_event_type": "LEAD",
        },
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
    print(f" -> Created Ad Set: {as_tf_id} (Optimization: OFFSITE_CONVERSIONS / LEAD)")

    cr_tf_id = build_video_creative(act_tf, token, "Tinton Falls", VIDEOS["tf"], LP_TF)
    created["tinton_creative"] = cr_tf_id
    print(f" -> Created Creative: {cr_tf_id}")

    ad_tf = graph("POST", f"act_{act_tf}/ads", token, {
        "name": "AI Video 1 — Tinton Falls RS (Leads)",
        "adset_id": as_tf_id,
        "creative": {"creative_id": cr_tf_id},
        "status": "PAUSED",
    })
    created["tinton_ad"] = ad_tf["id"]
    print(f" -> Created Ad: {ad_tf['id']} (PAUSED)")

    receipt_path = Path("launches/auto-image-remote-start/meta_leads_remake_result.json")
    receipt_path.write_text(json.dumps(created, indent=2) + "\n")
    print(f"\nWROTE {receipt_path}")


if __name__ == "__main__":
    main()
