#!/usr/bin/env python3
"""
Execute Eat Clean Bro Google PMax Campaign Build:
Account: Eat Clean Bro (2837637005 under Prod MCC 5671434588)
Campaign: AS | ECB | Google | PMax | Busy Season
Budget: $400.00/day
Bidding Strategy: Maximize Conversion Value
Status: PAUSED
"""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS, build_client

LOGIN_MCC = "5671434588"
CID = "2837637005"
LOGO_ASSET_RN = f"customers/{CID}/assets/103264847127"  # 1000x1000 Logo.png

GEO_STATES = [
    "21139",  # Connecticut
    "21142",  # Florida
    "21143",  # Georgia
    "21152",  # Massachusetts
    "21164",  # New Jersey
    "21167",  # New York
    "21171",  # Pennsylvania
]


def create_text_asset(client, cid: str, text: str) -> str:
    svc = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.text_asset.text = text
    return svc.mutate_assets(customer_id=cid, operations=[op]).results[0].resource_name


def upload_image(client, cid: str, path: str, name: str) -> str:
    svc = client.get_service("AssetService")
    with open(path, "rb") as f:
        data = f.read()
    op = client.get_type("AssetOperation")
    op.create.name = name
    op.create.type_ = client.enums.AssetTypeEnum.IMAGE
    op.create.image_asset.data = data
    return svc.mutate_assets(customer_id=cid, operations=[op]).results[0].resource_name


def main():
    print(f"=== EXECUTING ECB GOOGLE PMAX LIVE BUILD IN {CID} ===")
    client = build_client(LOGIN_MCC)
    camp_svc = client.get_service("CampaignService")
    budget_svc = client.get_service("CampaignBudgetService")
    crit_svc = client.get_service("CampaignCriterionService")
    gas = client.get_service("GoogleAdsService")
    ags_svc = client.get_service("AssetGroupSignalService")
    field_type = client.enums.AssetFieldTypeEnum

    # 1. Create Budget ($400/day = 400,000,000 micros)
    b_op = client.get_type("CampaignBudgetOperation")
    b = b_op.create
    b.name = f"AS | ECB | Google | PMax | Busy Season Budget {date.today().isoformat()}"
    b.amount_micros = 400_000_000
    b.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    b.explicitly_shared = False
    b_res = budget_svc.mutate_campaign_budgets(customer_id=CID, operations=[b_op])
    budget_rn = b_res.results[0].resource_name
    print(f"Created Budget: {budget_rn} ($400/day)")

    # 2. Create Campaign
    c_op = client.get_type("CampaignOperation")
    c = c_op.create
    c.name = "AS | ECB | Google | PMax | Busy Season"
    c.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.PERFORMANCE_MAX
    c.status = client.enums.CampaignStatusEnum.PAUSED
    c.campaign_budget = budget_rn
    c.maximize_conversion_value = client.get_type("MaximizeConversionValue")
    c.brand_guidelines_enabled = False
    c.contains_eu_political_advertising = (
        client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
    )

    c_res = camp_svc.mutate_campaigns(customer_id=CID, operations=[c_op])
    camp_rn = c_res.results[0].resource_name
    print(f"Created Campaign: {camp_rn} (Status: PAUSED, Bidding: Maximize Conversion Value)")

    # 3. Geo Criteria (7 delivery states)
    crit_ops = []
    for gid in GEO_STATES:
        op = client.get_type("CampaignCriterionOperation")
        op.create.campaign = camp_rn
        op.create.location.geo_target_constant = f"geoTargetConstants/{gid}"
        crit_ops.append(op)
    crit_svc.mutate_campaign_criteria(customer_id=CID, operations=[crit_ops])
    print(f"Targeted 7 States: {GEO_STATES}")

    # 4. Campaign Negative Keywords (from brief)
    brief_text = Path("launches/ecb/brief.txt").read_text()
    import re
    neg_match = re.search(r"Negative Keywords\n\t\*(.*?)(?=\n\t\n|\nLanding Page|\Z)", brief_text, re.DOTALL)
    neg_words = []
    if neg_match:
        for line in neg_match.group(1).split("\n"):
            clean = line.replace("*", "").strip()
            if clean and len(clean) <= 80:
                neg_words.append(clean)

    print(f"Adding {len(neg_words[:100])} Campaign-Level Negative Keywords...")
    neg_ops = []
    for nw in neg_words[:100]:
        op = client.get_type("CampaignCriterionOperation")
        op.create.campaign = camp_rn
        op.create.negative = True
        op.create.keyword.text = nw
        op.create.keyword.match_type = client.enums.KeywordMatchTypeEnum.BROAD
        neg_ops.append(op)
    crit_svc.mutate_campaign_criteria(customer_id=CID, operations=neg_ops)
    print("Added negative keywords successfully.")

    # 5. Upload Image Assets
    print("Uploading image crops for Busy Season Photos...")
    sq_imgs = []
    land_imgs = []
    port_imgs = []
    crop_dir = Path("launches/ecb/creatives")
    for i in range(1, 6):
        sq_p = crop_dir / f"ecb_busy_{i}_1x1.jpg"
        land_p = crop_dir / f"ecb_busy_{i}_191x100.jpg"
        port_p = crop_dir / f"ecb_busy_{i}_4x5.jpg"
        if sq_p.exists():
            sq_imgs.append(upload_image(client, CID, str(sq_p), f"ECB Busy Season {i} 1x1"))
        if land_p.exists():
            land_imgs.append(upload_image(client, CID, str(land_p), f"ECB Busy Season {i} 1.91x1"))
        if port_p.exists():
            port_imgs.append(upload_image(client, CID, str(port_p), f"ECB Busy Season {i} 4x5"))
    print(f"Uploaded: {len(sq_imgs)} square, {len(land_imgs)} landscape, {len(port_imgs)} portrait.")

    # 6. Parse 4 Asset Groups from Brief
    segments = [
        {
            "name": "1. High-Protein Achievers",
            "url": "https://eatcleanbro.com/collections/high-protein",
            "audience_id": "114940402",  # ECB Purchasers + Shopify high intent
            "range": (736, 825),
        },
        {
            "name": "2. Time-Starved Professionals",
            "url": "https://eatcleanbro.com/collections/best-sellers",
            "audience_id": "113679302",  # Lookalike + Similar
            "range": (927, 1016),
        },
        {
            "name": "3. Active Health-Conscious Households",
            "url": "https://eatcleanbro.com/",
            "audience_id": "101936622",  # ECB Purchasers
            "range": (1118, 1202),
        },
        {
            "name": "4. Best Sellers & Introductory Offer",
            "url": "https://eatcleanbro.com/collections/best-sellers",
            "audience_id": "116926173",  # Cart Abandoners + New
            "range": (1304, 1393),
        },
    ]

    lines = [l.strip() for l in brief_text.split("\n") if l.strip()]
    created_groups = []
    biz_rn = create_text_asset(client, CID, "Eat Clean Bro")

    for seg in segments:
        start, end = seg["range"]
        seg_lines = lines[start:end]

        # Extract bullets before Search Themes
        copy_lines = []
        st_lines = []
        is_st = False

        for l in seg_lines:
            if "Search Themes" in l:
                is_st = True
                continue
            if "Negative Keywords" in l:
                break
            if not l.startswith("*"):
                continue
            clean = l.replace("*", "").strip()
            if not clean:
                continue
            if is_st:
                if len(clean) <= 80:
                    st_lines.append(clean)
            else:
                copy_lines.append(clean)

        # Categorize copy_lines into short headlines, long headlines, and descriptions
        headlines = [c for c in copy_lines if len(c) <= 30][:15]
        long_headlines = [c for c in copy_lines if 30 < len(c) <= 90 and not c.endswith(".")][:5]
        descriptions = [c for c in copy_lines if c.endswith(".") and len(c) <= 90][:5]

        print(f"\nBuilding Asset Group: {seg['name']}...")
        print(f"  Headlines ({len(headlines)}): {headlines[:2]}...")
        print(f"  Long Headlines ({len(long_headlines)}): {long_headlines[:1]}...")
        print(f"  Descriptions ({len(descriptions)}): {descriptions[:1]}...")
        print(f"  Search Themes ({len(st_lines[:50])}): {st_lines[:2]}...")

        h_rns = [create_text_asset(client, CID, h) for h in headlines]
        lh_rns = [create_text_asset(client, CID, lh) for lh in long_headlines]
        d_rns = [create_text_asset(client, CID, d) for d in descriptions]

        temp_ag_rn = f"customers/{CID}/assetGroups/-1"
        ops = []

        m_op = client.get_type("MutateOperation")
        ag = m_op.asset_group_operation.create
        ag.resource_name = temp_ag_rn
        ag.name = seg["name"]
        ag.campaign = camp_rn
        ag.status = client.enums.AssetGroupStatusEnum.PAUSED
        ag.final_urls.append(seg["url"])
        ops.append(m_op)

        def link(asset_rn, f_type):
            link_op = client.get_type("MutateOperation")
            row = link_op.asset_group_asset_operation.create
            row.asset_group = temp_ag_rn
            row.asset = asset_rn
            row.field_type = f_type
            ops.append(link_op)

        link(biz_rn, field_type.BUSINESS_NAME)
        for hrn in h_rns:
            link(hrn, field_type.HEADLINE)
        for lhrn in lh_rns:
            link(lhrn, field_type.LONG_HEADLINE)
        for drn in d_rns:
            link(drn, field_type.DESCRIPTION)

        link(LOGO_ASSET_RN, field_type.LOGO)
        for img_rn in land_imgs:
            link(img_rn, field_type.MARKETING_IMAGE)
        for img_rn in sq_imgs:
            link(img_rn, field_type.SQUARE_MARKETING_IMAGE)
        for img_rn in port_imgs:
            link(img_rn, field_type.PORTRAIT_MARKETING_IMAGE)

        res = gas.mutate(customer_id=CID, mutate_operations=ops)
        ag_rn = None
        for r in res.mutate_operation_responses:
            if r.asset_group_result.resource_name:
                ag_rn = r.asset_group_result.resource_name
        print(f" -> Created Asset Group: {ag_rn}")

        # Attach Search Themes to Asset Group
        st_ops = []
        for st in st_lines[:50]:
            op = client.get_type("AssetGroupSignalOperation")
            op.create.asset_group = ag_rn
            op.create.search_theme.text = st
            st_ops.append(op)
        if st_ops:
            ags_svc.mutate_asset_group_signals(customer_id=CID, operations=st_ops)
            print(f" -> Attached {len(st_ops)} search themes")

        # Attach Audience Signal
        aud_op = client.get_type("AssetGroupSignalOperation")
        aud_op.create.asset_group = ag_rn
        aud_op.create.audience.audience = f"customers/{CID}/audiences/{seg['audience_id']}"
        ags_svc.mutate_asset_group_signals(customer_id=CID, operations=[aud_op])
        print(f" -> Attached Audience Signal: {seg['audience_id']}")

        created_groups.append({
            "name": seg["name"],
            "resource_name": ag_rn,
            "url": seg["url"],
            "search_themes_count": len(st_ops),
            "audience_id": seg["audience_id"],
        })
        time.sleep(2)

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign_resource_name": camp_rn,
        "campaign_name": "AS | ECB | Google | PMax | Busy Season",
        "budget_daily": 400.0,
        "bidding_strategy": "Maximize Conversion Value",
        "status": "PAUSED",
        "geo_states": GEO_STATES,
        "negative_keywords_count": len(neg_words[:100]),
        "asset_groups": created_groups,
    }

    out_file = Path("launches/ecb/google_pmax_live_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-ecb-google-pmax-live.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Eat Clean Bro Google PMax Live Build\n\n"
        f"- Customer ID: `{CID}`\n"
        f"- Campaign: `{camp_rn}` (PAUSED)\n"
        f"- Daily Budget: $400.00/day\n"
        f"- Bidding Strategy: Maximize Conversion Value\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
