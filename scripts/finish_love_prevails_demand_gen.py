#!/usr/bin/env python3
"""
Complete Love Prevails Google Demand Gen / YouTube Campaign Build:
Campaign: customers/7784742160/campaigns/24455997995 (AS | LP | Google | Demand Gen | Core Services)
Account: 7784742160 (Love Prevails under Prod MCC 5671434588)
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
CID = "7784742160"
CAMP_RN = "customers/7784742160/campaigns/24455997995"
US_GEO_ID = "2840"

LAND_RN = "customers/7784742160/assets/438476389254"
SQ_RN = "customers/7784742160/assets/438476389530"
LOGO_RN = "customers/7784742160/assets/438476389530"


def main():
    print(f"=== FINISHING LOVE PREVAILS DEMAND GEN BUILD {CAMP_RN} ===")
    client = build_client(LOGIN_MCC)
    ag_svc = client.get_service("AdGroupService")
    aga_svc = client.get_service("AdGroupAdService")
    agc_svc = client.get_service("AdGroupCriterionService")

    brief_text = Path("launches/brief-7784742160/brief.txt").read_text()
    lines = [l.strip() for l in brief_text.split("\n") if l.strip()]

    segments = [
        {
            "name": "Families Seeking Help | Intervention",
            "url": "https://www.loveprevailsllc.com/service-page/intervention-guidance",
            "range": (781, 820),
            "existing_ag_rn": "customers/7784742160/adGroups/204557184640",
        },
        {
            "name": "Families Seeking Help | Sober Transport",
            "url": "https://www.loveprevailsllc.com/service-page/sober-transport-assistance",
            "range": (820, 859),
            "existing_ag_rn": None,
        },
        {
            "name": "People Seeking Sober Support | Sober Companion",
            "url": "https://www.loveprevailsllc.com/sober-peer-service",
            "range": (859, 898),
            "existing_ag_rn": None,
        },
    ]

    created_groups = []

    for seg in segments:
        start, end = seg["range"]
        seg_lines = lines[start:end]

        copy_lines = []
        for l in seg_lines:
            if not l.startswith("*"): continue
            clean = l.replace("*", "").strip()
            if clean: copy_lines.append(clean)

        headlines = [c for c in copy_lines if len(c) <= 40 and not c.endswith(".")][:5]
        descriptions = [c for c in copy_lines if c.endswith(".") and len(c) <= 90][:5]

        print(f"\nProcessing Demand Gen Ad Group: {seg['name']}...")
        print(f"  Headlines: {len(headlines)} | Descriptions: {len(descriptions)}")

        ag_rn = seg["existing_ag_rn"]
        if not ag_rn:
            # Create Ad Group
            ag_op = client.get_type("AdGroupOperation")
            ag = ag_op.create
            ag.name = seg["name"]
            ag.campaign = CAMP_RN
            ag.status = client.enums.AdGroupStatusEnum.PAUSED

            ag_res = ag_svc.mutate_ad_groups(customer_id=CID, operations=[ag_op])
            ag_rn = ag_res.results[0].resource_name
            print(f" -> Created Ad Group: {ag_rn}")

            # Set Location on Ad Group Criterion: US Nationwide (2840)
            loc_op = client.get_type("AdGroupCriterionOperation")
            loc_op.create.ad_group = ag_rn
            loc_op.create.location.geo_target_constant = f"geoTargetConstants/{US_GEO_ID}"
            agc_svc.mutate_ad_group_criteria(customer_id=CID, operations=[loc_op])
            print(f" -> Targeted US nationwide on Ad Group Criterion ({US_GEO_ID})")

        # Create Demand Gen Multi Asset Ad
        aga_op = client.get_type("AdGroupAdOperation")
        aga = aga_op.create
        aga.ad_group = ag_rn
        aga.status = client.enums.AdGroupAdStatusEnum.PAUSED
        aga.ad.final_urls.append(seg["url"])

        dgen = aga.ad.demand_gen_multi_asset_ad
        dgen.business_name = "Love Prevails"

        for h in headlines:
            hl = client.get_type("AdTextAsset")
            hl.text = h
            dgen.headlines.append(hl)

        for d in descriptions:
            dl = client.get_type("AdTextAsset")
            dl.text = d
            dgen.descriptions.append(dl)

        img_land = client.get_type("AdImageAsset")
        img_land.asset = LAND_RN
        dgen.marketing_images.append(img_land)

        img_sq = client.get_type("AdImageAsset")
        img_sq.asset = SQ_RN
        dgen.square_marketing_images.append(img_sq)

        img_logo = client.get_type("AdImageAsset")
        img_logo.asset = LOGO_RN
        dgen.logo_images.append(img_logo)

        aga_res = aga_svc.mutate_ad_group_ads(customer_id=CID, operations=[aga_op])
        ad_rn = aga_res.results[0].resource_name
        print(f" -> Created Demand Gen Ad: {ad_rn}")

        created_groups.append({
            "name": seg["name"],
            "resource_name": ag_rn,
            "ad_resource_name": ad_rn,
            "url": seg["url"],
            "headlines_count": len(headlines),
            "descriptions_count": len(descriptions),
        })
        time.sleep(2)

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign_resource_name": CAMP_RN,
        "campaign_name": "AS | LP | Google | Demand Gen | Core Services",
        "budget_daily": 13.33,
        "bidding_strategy": "Maximize Conversions",
        "geo": "United States (2840)",
        "status": "PAUSED",
        "ad_groups": created_groups,
    }

    out_file = Path("launches/love-prevails/google_demand_gen_live_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-love-prevails-google-demand-gen-live.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Love Prevails Google Demand Gen / YouTube Live Build\n\n"
        f"- Customer ID: `{CID}`\n"
        f"- Campaign: `{CAMP_RN}` (PAUSED)\n"
        f"- Daily Budget: $13.33/day\n"
        f"- Bidding Strategy: Maximize Conversions\n"
        f"- Geo: United States nationwide (`geoTargetConstants/2840`)\n"
        f"- Total Ad Groups: {len(created_groups)}\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
