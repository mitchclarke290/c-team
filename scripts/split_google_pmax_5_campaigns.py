#!/usr/bin/env python3
"""
Split Auto Image Google PMax into 5 separate location campaigns:
Account: Auto Image- East (3442012546 under Prod MCC 5671434588)
Bidding Strategy: Maximize Conversions
Budget: $40.00/day per location (40_000_000 micros)
Status: PAUSED

Locations (5):
  1. East Brunswick (437 NJ-18: 40.4431, -74.3982, 7mi) | LP: https://quote.autoimage.com/rs-free-quote-brunswick1
  2. Egg Harbor City (831 W White Horse Pike: 39.5298, -74.6546, 7mi) | LP: https://eggharbor.autoimage.com/rs-free-quote-eggharbor
  3. Bricktown (10 Chambers Bridge Rd: 40.0631, -74.1378, 7mi) | LP: https://quote.autoimage.com/rs-free-quote-bricktown
  4. Tinton Falls (101 Stavbro Ln: 40.2923, -74.0837, 7mi) | LP: http://quote.autoimage.com/rs-free-quote-tinton-falls
  5. Sea Girt (519 Washington Blvd: 40.1340, -74.0415, 7mi) | LP: http://quote.autoimage.com/rs-free-quote-sea-girt)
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
OLD_CAMP_RN = "customers/3442012546/campaigns/24419256405"

LOGO_ASSET_RN = f"customers/{CID}/assets/68495533342"       # Auto Image.png (500x500)
LANDSCAPE_ASSET_RN = f"customers/{CID}/assets/71215574695"  # 1428x748 (1.91:1)
SQUARE_ASSET_RN = f"customers/{CID}/assets/68497501201"     # 1080x1080 (1.00:1)

LOCATIONS = [
    {
        "name": "East Brunswick",
        "camp_name": "AS | AIS | PMax | RS | East Brunswick",
        "url": "https://quote.autoimage.com/rs-free-quote-brunswick1",
        "lat": 40.4431,
        "lon": -74.3982,
    },
    {
        "name": "Egg Harbor City",
        "camp_name": "AS | AIS | PMax | RS | Egg Harbor",
        "url": "https://eggharbor.autoimage.com/rs-free-quote-eggharbor",
        "lat": 39.5298,
        "lon": -74.6546,
    },
    {
        "name": "Bricktown",
        "camp_name": "AS | AIS | PMax | RS | Bricktown",
        "url": "https://quote.autoimage.com/rs-free-quote-bricktown",
        "lat": 40.0631,
        "lon": -74.1378,
    },
    {
        "name": "Tinton Falls",
        "camp_name": "AS | AIS | PMax | RS | Tinton Falls",
        "url": "http://quote.autoimage.com/rs-free-quote-tinton-falls",
        "lat": 40.2923,
        "lon": -74.0837,
    },
    {
        "name": "Sea Girt",
        "camp_name": "AS | AIS | PMax | RS | Sea Girt",
        "url": "http://quote.autoimage.com/rs-free-quote-sea-girt",
        "lat": 40.1340,
        "lon": -74.0415,
    },
]


def create_text(client, text: str) -> str:
    asset_service = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.text_asset.text = text
    return asset_service.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name


def main():
    client = build_client(LOGIN_MCC)
    camp_service = client.get_service("CampaignService")
    budget_service = client.get_service("CampaignBudgetService")
    crit_service = client.get_service("CampaignCriterionService")
    gas = client.get_service("GoogleAdsService")
    field_type = client.enums.AssetFieldTypeEnum

    print("=== SPLITTING GOOGLE PMAX INTO 5 DEDICATED LOCATION CAMPAIGNS ===")

    # 1. Remove old combined campaign
    print("\n1. Removing old combined campaign...")
    try:
        remove_op = client.get_type("CampaignOperation")
        remove_op.remove = OLD_CAMP_RN
        camp_service.mutate_campaigns(customer_id=CID, operations=[remove_op])
        print(f" -> Removed old campaign {OLD_CAMP_RN}")
    except Exception as e:
        print(f" -> Note on removing old campaign: {e}")

    # 2. Text assets
    print("\n2. Creating text assets...")
    biz_rn = create_text(client, "Auto Image")
    h_common = [
        create_text(client, "Warm Car Every Morning"),
        create_text(client, "Step Into A Warm Car"),
        create_text(client, "Defrost Your Car Early"),
        create_text(client, "Start Car From Your Phone"),
        create_text(client, "Pro Remote Start Installs"),
        create_text(client, "Auto Image Remote Start"),
        create_text(client, "Factory Key Fob Start"),
        create_text(client, "DroneMobile Remote Starts"),
        create_text(client, "Compustar Remote Starters"),
        create_text(client, "Push To Start Compatible"),
        create_text(client, "Serving NJ Since 1987"),
        create_text(client, "Clean Factory-Grade Wiring"),
        create_text(client, "Beat The Freezing Cold"),
        create_text(client, "Defrost Icy Windshields"),
    ]

    lh_common = [
        create_text(client, "Step Into a Pre-Warmed Defrosted Vehicle Every Single Freezing Winter Morning in NJ"),
        create_text(client, "Control Your Engine and Cabin Heating Seamlessly from Your Factory Remote or Phone"),
        create_text(client, "Auto Image Delivers Factory-Grade Remote Starter Installations Across New Jersey Shops"),
        create_text(client, "Never Scrape Ice or Sit in a Freezing Vehicle Again on Cold Morning Commutes in NJ"),
        create_text(client, "Upgrade Your Daily Commute With Reliable Compustar and Dronemobile Remote Start Systems"),
    ]

    d_common = [
        create_text(client, "Defrost icy windows and warm your cabin from inside your home. Book an install today."),
        create_text(client, "Factory key fob integration and smartphone control with long-range Compustar systems."),
        create_text(client, "Expert automotive electronics technicians serving New Jersey vehicle owners since 1987."),
        create_text(client, "Clean, professional installation without cutting factory wires or causing battery drain."),
        create_text(client, "Step into a warm car every winter morning with reliable push-button or key-turn start."),
    ]

    created_campaigns = []

    # 3. Create 5 individual PMax campaigns
    for idx, loc in enumerate(LOCATIONS):
        time.sleep(2)
        print(f"\nBuilding Campaign for {loc['name']}...")

        # Budget ($40.00/day = 40,000,000 micros)
        b_op = client.get_type("CampaignBudgetOperation")
        b = b_op.create
        b.name = f"{loc['camp_name']} Budget {date.today().isoformat()}"
        b.amount_micros = 40_000_000
        b.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
        b.explicitly_shared = False
        b_res = budget_service.mutate_campaign_budgets(customer_id=CID, operations=[b_op])
        b_rn = b_res.results[0].resource_name

        # Campaign
        c_op = client.get_type("CampaignOperation")
        c = c_op.create
        c.name = loc["camp_name"]
        c.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.PERFORMANCE_MAX
        c.status = client.enums.CampaignStatusEnum.PAUSED
        c.campaign_budget = b_rn
        c.maximize_conversions = client.get_type("MaximizeConversions")
        c.brand_guidelines_enabled = False
        c.contains_eu_political_advertising = (
            client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
        )

        c_res = camp_service.mutate_campaigns(customer_id=CID, operations=[c_op])
        camp_rn = c_res.results[0].resource_name
        print(f" -> Created Campaign: {camp_rn} (Budget: $40/day, Bidding: Maximize Conversions, PAUSED)")

        # Proximity Geo Target (7-mile radius around store)
        crit_op = client.get_type("CampaignCriterionOperation")
        crit = crit_op.create
        crit.campaign = camp_rn
        crit.proximity.geo_point.latitude_in_micro_degrees = int(loc["lat"] * 1_000_000)
        crit.proximity.geo_point.longitude_in_micro_degrees = int(loc["lon"] * 1_000_000)
        crit.proximity.radius = 7.0
        crit.proximity.radius_units = client.enums.ProximityRadiusUnitsEnum.MILES
        crit_service.mutate_campaign_criteria(customer_id=CID, operations=[crit_op])
        print(f" -> Set 7-mile Proximity Target around ({loc['lat']}, {loc['lon']})")

        # Create Asset Group atomically
        loc_h_rn = create_text(client, f"Remote Start {loc['name']}")
        headlines = [loc_h_rn] + h_common

        temp_ag_rn = f"customers/{CID}/assetGroups/-1"
        ops = []

        m_op = client.get_type("MutateOperation")
        ag = m_op.asset_group_operation.create
        ag.resource_name = temp_ag_rn
        ag.name = f"RS — {loc['name']}"
        ag.campaign = camp_rn
        ag.status = client.enums.AssetGroupStatusEnum.PAUSED
        ag.final_urls.append(loc["url"])
        ops.append(m_op)

        def link(asset_rn, f_type):
            link_op = client.get_type("MutateOperation")
            row = link_op.asset_group_asset_operation.create
            row.asset_group = temp_ag_rn
            row.asset = asset_rn
            row.field_type = f_type
            ops.append(link_op)

        link(biz_rn, field_type.BUSINESS_NAME)
        for hrn in headlines:
            link(hrn, field_type.HEADLINE)
        for lhrn in lh_common:
            link(lhrn, field_type.LONG_HEADLINE)
        for drn in d_common:
            link(drn, field_type.DESCRIPTION)
        link(LOGO_ASSET_RN, field_type.LOGO)
        link(LANDSCAPE_ASSET_RN, field_type.MARKETING_IMAGE)
        link(SQUARE_ASSET_RN, field_type.SQUARE_MARKETING_IMAGE)

        for attempt in range(3):
            try:
                res = gas.mutate(customer_id=CID, mutate_operations=ops)
                ag_rn = None
                for r in res.mutate_operation_responses:
                    if r.asset_group_result.resource_name:
                        ag_rn = r.asset_group_result.resource_name
                print(f" -> Created Asset Group: {ag_rn}")
                created_campaigns.append({
                    "location": loc["name"],
                    "campaign_name": loc["camp_name"],
                    "campaign_resource_name": camp_rn,
                    "budget_resource_name": b_rn,
                    "budget_daily": 40.0,
                    "asset_group_resource_name": ag_rn,
                    "url": loc["url"],
                })
                break
            except Exception as e:
                print(f" -> Retry {attempt+1} on {loc['name']}: {e}")
                time.sleep(3)

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "bidding_strategy": "Maximize Conversions",
        "status": "PAUSED",
        "campaigns": created_campaigns,
    }

    out_file = Path("launches/auto-image-remote-start/google_pmax_5_campaigns_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-auto-image-google-pmax-5-campaigns.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Auto Image Google PMax 5 Campaigns Split\n\n"
        f"- Customer ID: `{CID}`\n"
        f"- Bidding Strategy: Maximize Conversions\n"
        f"- Status: PAUSED\n"
        f"- Total Budget: $200.00/day ($40.00/day x 5 locations)\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
