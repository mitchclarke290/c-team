#!/usr/bin/env python3
"""
Rebuild Meta Lead Gen campaigns in Sea Girt and Tinton Falls with 3 distinct ad sets each:
1. Detailed Targeting from brief (Cold Interests: Commuting, Automobiles, Car tuning, Winter, Age 25-65+, 7mi)
2. Conversion Lookalike Audiences (1% Website, IG, FB Engagement LALs, 7mi)
3. Retargeting Custom Audiences (Website Engagement, IG, FB Engagers, 7mi)

All optimizing for OFFSITE_CONVERSIONS / LEAD with Pixel 823053768707683, all PAUSED.
Budget per location: $40/day total ($14 cold, $13 LAL, $13 RT).
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, graph, load_token
from gads_client import RUNS

PAGE_ID = "323165047835920"
PIXEL_ID = "823053768707683"

# Sea Girt (act_1219422206571286)
ACT_SG = act_digits("act_1219422206571286")
CAMP_SG_ID = "120250843575980507"
LOC_SG = [{"latitude": 40.1340, "longitude": -74.0415, "radius": 7.0, "distance_unit": "mile"}]
LP_SG = "https://quote.autoimage.com/rs-free-quote-seagirt"
CR_SG_ID = "975992822233533"

LAL_SG = [
    {"id": "120224434068320507", "name": "LAL 1% Website Engagement"},
    {"id": "120224434050890507", "name": "LAL 1% IG Engagement"},
    {"id": "120224434043090507", "name": "LAL 1% FB Engagement"},
    {"id": "120231993019080507", "name": "LAL 1% Coating V1"},
]

RT_SG = [
    {"id": "120224434067730507", "name": "Custom Audience - Website Engagement"},
    {"id": "120224434041170507", "name": "Custom Audience - FB Engagement"},
    {"id": "120224433984440507", "name": "Custom Audience - IG Engagement"},
]

# Tinton Falls (act_792421050533636)
ACT_TF = act_digits("act_792421050533636")
CAMP_TF_ID = "120251590404810223"
LOC_TF = [{"latitude": 40.2923, "longitude": -74.0837, "radius": 7.0, "distance_unit": "mile"}]
LP_TF = "https://quote.autoimage.com/rs-free-quote-tf"
CR_TF_ID = "1295942909343768"

LAL_TF = [
    {"id": "120239713003580223", "name": "LAL 1% Pixel Engagement"},
    {"id": "120239713145420223", "name": "LAL 1% FB Engagement"},
    {"id": "120239713135420223", "name": "LAL 1% IG Engagement"},
    {"id": "120242369753500223", "name": "LAL 1% Truck Accessories Testimonial"},
]

RT_TF = [
    {"id": "120239712975160223", "name": "Custom Audience - Pixel Engagement"},
    {"id": "120239713142590223", "name": "Custom Audience - FB Engagement"},
    {"id": "120239713133770223", "name": "Custom Audience - IG Engagement"},
]

# Detailed interests from brief
INTERESTS_BRIEF = [
    {"id": "6003176678152"},  # Automobiles
    {"id": "6003133486214"},  # Vehicles
    {"id": "6003644639220"},  # Car tuning
    {"id": "6003428134689"},  # Aftermarket (automotive)
    {"id": "6003469834063"},  # Driving
]


def rebuild_campaign_adsets(act: str, camp_id: str, loc_name: str, loc_geo: list, cr_id: str, lal_audiences: list, rt_audiences: list, token: str) -> list[dict]:
    print(f"\n--- Rebuilding {loc_name} in act_{act} (Campaign {camp_id}) ---")

    # Clean existing adsets
    existing = graph("GET", f"{camp_id}/adsets?fields=id,name", token).get("data", [])
    for a in existing:
        graph("DELETE", a["id"], token)
        print(f" -> Deleted previous adset {a['id']} ('{a['name']}')")

    promoted = {"pixel_id": PIXEL_ID, "custom_event_type": "LEAD"}
    adsets_created = []

    # 1. Cold / Brief Detailed Targeting ($14/day)
    as1_payload = {
        "name": f"{loc_name} | Cold Interests (Brief) | $14/day",
        "campaign_id": camp_id,
        "status": "PAUSED",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted_object": promoted,
        "daily_budget": 1400,
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
        "targeting": {
            "geo_locations": {"custom_locations": loc_geo},
            "age_min": 25,
            "age_max": 65,
            "flexible_spec": [{"interests": INTERESTS_BRIEF}],
            "targeting_automation": {"advantage_audience": 0},
        },
    }
    as1 = graph("POST", f"act_{act}/adsets", token, as1_payload)
    ad1 = graph("POST", f"act_{act}/ads", token, {
        "name": f"AI Video 1 — {loc_name} RS (Cold Interests)",
        "adset_id": as1["id"],
        "creative": {"creative_id": cr_id},
        "status": "PAUSED",
    })
    print(f" -> Created Ad Set 1: Cold Interests (ID {as1['id']}) | Ad {ad1['id']}")
    adsets_created.append({"name": as1_payload["name"], "id": as1["id"], "ad_id": ad1["id"]})

    # 2. Conversion Lookalike Audiences ($13/day)
    as2_payload = {
        "name": f"{loc_name} | Conversion LALs | $13/day",
        "campaign_id": camp_id,
        "status": "PAUSED",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted_object": promoted,
        "daily_budget": 1300,
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
        "targeting": {
            "geo_locations": {"custom_locations": loc_geo},
            "custom_audiences": [{"id": a["id"]} for a in lal_audiences],
            "targeting_automation": {"advantage_audience": 0},
        },
    }
    as2 = graph("POST", f"act_{act}/adsets", token, as2_payload)
    ad2 = graph("POST", f"act_{act}/ads", token, {
        "name": f"AI Video 1 — {loc_name} RS (Conversion LAL)",
        "adset_id": as2["id"],
        "creative": {"creative_id": cr_id},
        "status": "PAUSED",
    })
    print(f" -> Created Ad Set 2: Conversion LALs (ID {as2['id']}) | Ad {ad2['id']}")
    adsets_created.append({"name": as2_payload["name"], "id": as2["id"], "ad_id": ad2["id"]})

    # 3. Retargeting Custom Audiences ($13/day)
    as3_payload = {
        "name": f"{loc_name} | Retargeting Audiences | $13/day",
        "campaign_id": camp_id,
        "status": "PAUSED",
        "billing_event": "IMPRESSIONS",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted_object": promoted,
        "daily_budget": 1300,
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
        "targeting": {
            "geo_locations": {"custom_locations": loc_geo},
            "custom_audiences": [{"id": a["id"]} for a in rt_audiences],
            "targeting_automation": {"advantage_audience": 0},
        },
    }
    as3 = graph("POST", f"act_{act}/adsets", token, as3_payload)
    ad3 = graph("POST", f"act_{act}/ads", token, {
        "name": f"AI Video 1 — {loc_name} RS (Retargeting)",
        "adset_id": as3["id"],
        "creative": {"creative_id": cr_id},
        "status": "PAUSED",
    })
    print(f" -> Created Ad Set 3: Retargeting Audiences (ID {as3['id']}) | Ad {ad3['id']}")
    adsets_created.append({"name": as3_payload["name"], "id": as3["id"], "ad_id": ad3["id"]})

    return adsets_created


def main():
    token = load_token()
    results = {}

    print("=== REBUILDING META CAMPAIGNS WITH 3 AD SETS EACH (COLD, LAL, RETARGETING) ===")

    # Sea Girt
    results["sea_girt"] = rebuild_campaign_adsets(
        ACT_SG, CAMP_SG_ID, "Sea Girt", LOC_SG, CR_SG_ID, LAL_SG, RT_SG, token
    )

    # Tinton Falls
    results["tinton_falls"] = rebuild_campaign_adsets(
        ACT_TF, CAMP_TF_ID, "Tinton Falls", LOC_TF, CR_TF_ID, LAL_TF, RT_TF, token
    )

    receipt = {
        "date": date.today().isoformat(),
        "pixel_id": PIXEL_ID,
        "objective": "OUTCOME_LEADS",
        "optimization": "OFFSITE_CONVERSIONS",
        "results": results,
    }

    out_file = Path("launches/auto-image-remote-start/meta_3_adsets_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-auto-image-meta-3-adsets.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Auto Image Meta 3 Ad Sets per Location\n\n"
        f"- Objective: OUTCOME_LEADS\n"
        f"- Optimization: OFFSITE_CONVERSIONS (LEAD)\n"
        f"- Structure: 3 ad sets per location (Cold Interests, Conversion LALs, Retargeting)\n"
        f"- Status: PAUSED\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
