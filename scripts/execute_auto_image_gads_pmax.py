#!/usr/bin/env python3
"""
Create Google Ads Performance Max Campaign for Auto Image Remote Start:
Account: Auto Image- East (3442012546 under Prod MCC 5671434588)
Budget: $200.00/day ($40/day x 5 locations)
Status: PAUSED
Asset Groups (5):
  1. East Brunswick (LP: https://quote.autoimage.com/rs-free-quote-brunswick1)
  2. Egg Harbor City (LP: https://eggharbor.autoimage.com/rs-free-quote-eggharbor)
  3. Bricktown (LP: https://quote.autoimage.com/rs-free-quote-bricktown)
  4. Tinton Falls (LP: http://quote.autoimage.com/rs-free-quote-tinton-falls)
  5. Sea Girt (LP: http://quote.autoimage.com/rs-free-quote-sea-girt)
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gads_client import RUNS, build_client

LOGIN_MCC = "5671434588"
CID = "3442012546"

# Existing verified assets in Auto Image- East account:
LOGO_ASSET_RN = f"customers/{CID}/assets/68495533342"       # Auto Image.png
LANDSCAPE_ASSET_RN = f"customers/{CID}/assets/71215574695"  # autoimage 1.91:1
SQUARE_ASSET_RN = f"customers/{CID}/assets/71215578004"     # autoimage square

LOCATIONS = [
    {
        "name": "East Brunswick",
        "group_name": "RS — East Brunswick",
        "url": "https://quote.autoimage.com/rs-free-quote-brunswick1",
    },
    {
        "name": "Egg Harbor City",
        "group_name": "RS — Egg Harbor City",
        "url": "https://eggharbor.autoimage.com/rs-free-quote-eggharbor",
    },
    {
        "name": "Bricktown",
        "group_name": "RS — Bricktown",
        "url": "https://quote.autoimage.com/rs-free-quote-bricktown",
    },
    {
        "name": "Tinton Falls",
        "group_name": "RS — Tinton Falls",
        "url": "http://quote.autoimage.com/rs-free-quote-tinton-falls",
    },
    {
        "name": "Sea Girt",
        "group_name": "RS — Sea Girt",
        "url": "http://quote.autoimage.com/rs-free-quote-sea-girt",
    },
]


def create_text_asset(client, cid: str, text: str) -> str:
    asset_service = client.get_service("AssetService")
    operation = client.get_type("AssetOperation")
    asset = operation.create
    asset.text_asset.text = text
    response = asset_service.mutate_assets(customer_id=cid, operations=[operation])
    return response.results[0].resource_name


def main():
    print(f"=== CREATING AUTO IMAGE GOOGLE PMAX CAMPAIGN IN {CID} ===")
    client = build_client(LOGIN_MCC)

    # 1. Create Budget ($200.00/day)
    budget_service = client.get_service("CampaignBudgetService")
    budget_op = client.get_type("CampaignBudgetOperation")
    budget = budget_op.create
    budget.name = f"AS | AIS | PMax | RS Budget {date.today().isoformat()}"
    budget.amount_micros = 200_000_000  # $200/day
    budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    budget.explicitly_shared = False
    budget_res = budget_service.mutate_campaign_budgets(customer_id=CID, operations=[budget_op])
    budget_rn = budget_res.results[0].resource_name
    print(f"Created Budget: {budget_rn}")

    # 2. Create Campaign (PAUSED)
    campaign_service = client.get_service("CampaignService")
    campaign_op = client.get_type("CampaignOperation")
    campaign = campaign_op.create
    campaign.name = "AS | AIS | PMax | RS | All Locations"
    campaign.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.PERFORMANCE_MAX
    campaign.status = client.enums.CampaignStatusEnum.PAUSED
    campaign.campaign_budget = budget_rn
    campaign.brand_guidelines_enabled = False
    campaign.contains_eu_political_advertising = (
        client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
    )
    campaign.maximize_conversions = client.get_type("MaximizeConversions")

    camp_res = campaign_service.mutate_campaigns(customer_id=CID, operations=[campaign_op])
    camp_rn = camp_res.results[0].resource_name
    print(f"Created Campaign: {camp_rn} (Status: PAUSED)")

    # 3. Add Geo Targeting: New Jersey (geoTargetConstants/21167)
    criterion_service = client.get_service("CampaignCriterionService")
    crit_op = client.get_type("CampaignCriterionOperation")
    crit = crit_op.create
    crit.campaign = camp_rn
    crit.location.geo_target_constant = "geoTargetConstants/21167"  # New Jersey
    criterion_service.mutate_campaign_criteria(customer_id=CID, operations=[crit_op])
    print("Targeted Geo: New Jersey")

    # 4. Create Business Name asset
    biz_name_rn = create_text_asset(client, CID, "Auto Image")

    # Common headlines & descriptions
    headlines_text = [
        "Warm Car Every Morning",
        "Step Into A Warm Car",
        "Defrost Your Car Early",
        "Start Car From Your Phone",
        "Pro Remote Start Installs",
        "Auto Image Remote Start",
        "Factory Key Fob Start",
        "DroneMobile Remote Starts",
        "Compustar Remote Starters",
        "Push To Start Compatible",
        "Serving NJ Since 1987",
        "Clean Factory-Grade Wiring",
        "Beat The Freezing Cold",
        "Defrost Icy Windshields",
        "Get A Quick Online Quote",
    ]

    long_headlines_text = [
        "Step Into a Pre-Warmed Defrosted Vehicle Every Single Freezing Winter Morning in NJ",
        "Control Your Engine and Cabin Heating Seamlessly from Your Factory Remote or Phone",
        "Auto Image Delivers Factory-Grade Remote Starter Installations Across New Jersey Shops",
        "Never Scrape Ice or Sit in a Freezing Vehicle Again on Cold Morning Commutes in NJ",
        "Upgrade Your Daily Commute With Reliable Compustar and Dronemobile Remote Start Systems",
    ]

    descriptions_text = [
        "Defrost icy windows and warm your cabin from inside your home. Book an install today.",
        "Factory key fob integration and smartphone control with long-range Compustar systems.",
        "Expert automotive electronics technicians serving New Jersey vehicle owners since 1987.",
        "Clean, professional installation without cutting factory wires or causing battery drain.",
        "Step into a warm car every winter morning with reliable push-button or key-turn start.",
    ]

    print("\nCreating Text Assets for Asset Groups...")
    headline_rns = [create_text_asset(client, CID, h) for h in headlines_text]
    long_headline_rns = [create_text_asset(client, CID, lh) for lh in long_headlines_text]
    description_rns = [create_text_asset(client, CID, d) for d in descriptions_text]

    # 5. Create Asset Groups & Link Assets
    ag_service = client.get_service("AssetGroupService")
    link_service = client.get_service("AssetGroupAssetService")
    field_type_enum = client.enums.AssetFieldTypeEnum

    created_groups = []
    for loc in LOCATIONS:
        # Create location specific headline
        loc_h_rn = create_text_asset(client, CID, f"Remote Start {loc['name']}")
        group_headlines = [loc_h_rn] + headline_rns[:14]

        # Asset Group
        ag_op = client.get_type("AssetGroupOperation")
        ag = ag_op.create
        ag.name = loc["group_name"]
        ag.campaign = camp_rn
        ag.status = client.enums.AssetGroupStatusEnum.PAUSED
        ag.final_urls.append(loc["url"])

        ag_res = ag_service.mutate_asset_groups(customer_id=CID, operations=[ag_op])
        ag_rn = ag_res.results[0].resource_name
        created_groups.append({"name": loc["group_name"], "resource_name": ag_rn, "url": loc["url"]})
        print(f"\nCreated Asset Group: {loc['group_name']} -> {ag_rn}")

        # Link Assets
        link_ops = []

        def add_link(asset_rn, field_type):
            op = client.get_type("AssetGroupAssetOperation")
            link = op.create
            link.asset_group = ag_rn
            link.asset = asset_rn
            link.field_type = field_type
            link_ops.append(op)

        # Business Name
        add_link(biz_name_rn, field_type_enum.BUSINESS_NAME)

        # Headlines
        for hrn in group_headlines:
            add_link(hrn, field_type_enum.HEADLINE)

        # Long Headlines
        for lhrn in long_headline_rns:
            add_link(lhrn, field_type_enum.LONG_HEADLINE)

        # Descriptions
        for drn in description_rns:
            add_link(drn, field_type_enum.DESCRIPTION)

        # Images & Logo
        add_link(LOGO_ASSET_RN, field_type_enum.LOGO)
        add_link(LANDSCAPE_ASSET_RN, field_type_enum.MARKETING_IMAGE)
        add_link(SQUARE_ASSET_RN, field_type_enum.SQUARE_MARKETING_IMAGE)

        link_res = link_service.mutate_asset_group_assets(customer_id=CID, operations=link_ops)
        print(f" -> Linked {len(link_res.results)} assets to {loc['group_name']}")

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign_resource_name": camp_rn,
        "budget_resource_name": budget_rn,
        "budget_daily_micros": 200_000_000,
        "asset_groups": created_groups,
    }

    out_file = Path("launches/auto-image-remote-start/google_pmax_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-auto-image-google-pmax-live.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Auto Image Google PMax Live Build\n\n"
        f"- Customer ID: `{CID}`\n"
        f"- Status: PAUSED\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
