#!/usr/bin/env python3
"""
Apply Search Themes and Negative Keywords to all 5 Auto Image PMax Campaigns:
Account: Auto Image- East (3442012546 under Prod MCC 5671434588)

1. Search Themes (AssetGroupSignalService):
   - 9 common remote start themes from brief
   - 1 location-specific search theme per asset group

2. Negative Keywords (CampaignCriterionService):
   - 10 core negative keywords from brief (diy, how to, tutorial, etc.)
   - Cross-location negative keywords (each campaign excludes the other 4 location names)
"""
from __future__ import annotations

import json
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS, build_client

LOGIN_MCC = "5671434588"
CID = "3442012546"

CAMPAIGNS = [
    {
        "name": "East Brunswick",
        "camp_id": "24426571178",
        "ag_id": "6768556064",
        "loc_theme": "remote start east brunswick nj",
        "loc_negatives": ["Brick", "Bricktown", "Egg Harbor", "Egg Harbor City", "Tinton Falls", "Sea Girt"],
    },
    {
        "name": "Egg Harbor City",
        "camp_id": "24426571568",
        "ag_id": "6768520669",
        "loc_theme": "remote start egg harbor city nj",
        "loc_negatives": ["East Brunswick", "Brick", "Bricktown", "Tinton Falls", "Sea Girt"],
    },
    {
        "name": "Bricktown",
        "camp_id": "24432294385",
        "ag_id": "6768556067",
        "loc_theme": "remote start brick nj",
        "loc_negatives": ["East Brunswick", "Egg Harbor", "Egg Harbor City", "Tinton Falls", "Sea Girt"],
    },
    {
        "name": "Tinton Falls",
        "camp_id": "24432294394",
        "ag_id": "6768523564",
        "loc_theme": "remote start tinton falls nj",
        "loc_negatives": ["East Brunswick", "Egg Harbor", "Egg Harbor City", "Brick", "Bricktown", "Sea Girt"],
    },
    {
        "name": "Sea Girt",
        "camp_id": "24421403433",
        "ag_id": "6768559847",
        "loc_theme": "remote start sea girt nj",
        "loc_negatives": ["East Brunswick", "Egg Harbor", "Egg Harbor City", "Brick", "Bricktown", "Tinton Falls"],
    },
]

COMMON_SEARCH_THEMES = [
    "remote car starter installation",
    "remote start installers near me",
    "compustar remote starter dealers",
    "dronemobile smartphone remote start",
    "2 way remote start systems",
    "car remote start installation cost",
    "push to start remote starters",
    "factory key fob remote start",
    "winter car remote starter",
]

CORE_NEGATIVE_KEYWORDS = [
    "diy",
    "how to",
    "tutorial",
    "youtube",
    "wiring diagram",
    "free",
    "cheap",
    "salvage",
    "used",
    "craigslist",
]


def main():
    print(f"=== APPLYING SEARCH THEMES & NEGATIVES TO PMAX CAMPAIGNS IN {CID} ===")
    client = build_client(LOGIN_MCC)
    ags_service = client.get_service("AssetGroupSignalService")
    cc_service = client.get_service("CampaignCriterionService")
    match_type_enum = client.enums.KeywordMatchTypeEnum.BROAD

    applied = []

    for item in CAMPAIGNS:
        loc_name = item["name"]
        camp_id = item["camp_id"]
        ag_id = item["ag_id"]
        camp_rn = f"customers/{CID}/campaigns/{camp_id}"
        ag_rn = f"customers/{CID}/assetGroups/{ag_id}"

        print(f"\nProcessing {loc_name} (Campaign {camp_id} | Asset Group {ag_id})...")

        # 1. Search Themes
        themes = COMMON_SEARCH_THEMES + [item["loc_theme"]]
        print(f" -> Adding {len(themes)} search themes to Asset Group {ag_id}...")
        signal_ops = []
        for theme in themes:
            op = client.get_type("AssetGroupSignalOperation")
            signal = op.create
            signal.asset_group = ag_rn
            signal.search_theme.text = theme
            signal_ops.append(op)

        ags_res = ags_service.mutate_asset_group_signals(customer_id=CID, operations=signal_ops)
        print(f"    Added {len(ags_res.results)} search theme signals.")

        # 2. Negative Keywords (Core + Cross-Location)
        negatives = CORE_NEGATIVE_KEYWORDS + item["loc_negatives"]
        print(f" -> Adding {len(negatives)} negative keywords (including cross-location) to Campaign {camp_id}...")
        crit_ops = []
        for term in negatives:
            op = client.get_type("CampaignCriterionOperation")
            crit = op.create
            crit.campaign = camp_rn
            crit.negative = True
            crit.keyword.text = term
            crit.keyword.match_type = match_type_enum
            crit_ops.append(op)

        cc_res = cc_service.mutate_campaign_criteria(customer_id=CID, operations=crit_ops)
        print(f"    Added {len(cc_res.results)} campaign negative keywords.")

        applied.append({
            "location": loc_name,
            "campaign_id": camp_id,
            "asset_group_id": ag_id,
            "search_themes_count": len(ags_res.results),
            "negative_keywords_count": len(cc_res.results),
            "cross_location_negatives": item["loc_negatives"],
        })
        time.sleep(1)

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "applied": applied,
    }
    receipt_file = Path("launches/auto-image-remote-start/pmax_themes_and_negatives_result.json")
    receipt_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {receipt_file}")

    run_log = RUNS / f"{date.today().isoformat()}-auto-image-pmax-themes-and-negatives.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Auto Image PMax Themes and Negatives\n\n"
        f"- Customer ID: `{CID}`\n"
        f"- Campaigns processed: 5\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
