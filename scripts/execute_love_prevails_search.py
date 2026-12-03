#!/usr/bin/env python3
"""
Execute Love Prevails Google Search Campaign Build:
Account: Love Prevails (7784742160 under Prod MCC 5671434588)
Campaign: AS | LP | Google | Search | Core Services
Budget: $20.00/day (part of $1,000/mo budget)
Bidding: Maximize Conversions
Status: PAUSED
Geo: United States nationwide (geoTargetConstants/2840)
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
US_GEO_ID = "2840"


def main():
    print(f"=== EXECUTING LOVE PREVAILS GOOGLE SEARCH BUILD IN {CID} ===")
    client = build_client(LOGIN_MCC)
    camp_svc = client.get_service("CampaignService")
    budget_svc = client.get_service("CampaignBudgetService")
    crit_svc = client.get_service("CampaignCriterionService")
    ag_svc = client.get_service("AdGroupService")
    aga_svc = client.get_service("AdGroupAdService")
    agc_svc = client.get_service("AdGroupCriterionService")

    # 1. Budget ($20.00/day = 20,000,000 micros)
    b_op = client.get_type("CampaignBudgetOperation")
    b = b_op.create
    b.name = f"AS | LP | Google | Search Budget {date.today().isoformat()}"
    b.amount_micros = 20_000_000
    b.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    b.explicitly_shared = False
    b_res = budget_svc.mutate_campaign_budgets(customer_id=CID, operations=[b_op])
    budget_rn = b_res.results[0].resource_name
    print(f"Created Budget: {budget_rn} ($20.00/day)")

    # 2. Search Campaign
    c_op = client.get_type("CampaignOperation")
    c = c_op.create
    c.name = "AS | LP | Google | Search | Core Services"
    c.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.SEARCH
    c.status = client.enums.CampaignStatusEnum.PAUSED
    c.campaign_budget = budget_rn
    c.maximize_conversions = client.get_type("MaximizeConversions")
    c.contains_eu_political_advertising = (
        client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
    )

    c_res = camp_svc.mutate_campaigns(customer_id=CID, operations=[c_op])
    camp_rn = c_res.results[0].resource_name
    print(f"Created Campaign: {camp_rn} (Status: PAUSED, Bidding: Maximize Conversions)")

    # 3. Geo Targeting: United States nationwide (2840)
    crit_op = client.get_type("CampaignCriterionOperation")
    crit_op.create.campaign = camp_rn
    crit_op.create.location.geo_target_constant = f"geoTargetConstants/{US_GEO_ID}"
    crit_svc.mutate_campaign_criteria(customer_id=CID, operations=[crit_op])
    print(f"Targeted Geo: United States nationwide (geoTargetConstants/{US_GEO_ID})")

    # 4. Parse Ad Groups from plan.json
    plan_path = Path("launches/love-prevails/plan.json")
    plan_data = json.loads(plan_path.read_text())
    ad_groups = plan_data["campaign"]["ad_groups"]

    created_groups = []

    for ag_data in ad_groups:
        ag_name = ag_data["name"]
        final_url = ag_data["final_urls"][0]
        headlines = ag_data["headlines"][:15]
        descriptions = ag_data["descriptions"][:4]
        keywords = ag_data["keywords"]
        negatives = ag_data["negative_keywords"]

        print(f"\nBuilding Ad Group: {ag_name}...")
        print(f"  Headlines: {len(headlines)} | Descriptions: {len(descriptions)} | Keywords: {len(keywords)} | Negatives: {len(negatives)}")

        # Create Ad Group
        ag_op = client.get_type("AdGroupOperation")
        ag = ag_op.create
        ag.name = ag_name
        ag.campaign = camp_rn
        ag.status = client.enums.AdGroupStatusEnum.PAUSED
        ag.type_ = client.enums.AdGroupTypeEnum.SEARCH_STANDARD
        ag.cpc_bid_micros = 4_000_000  # Default CPC $4.00

        ag_res = ag_svc.mutate_ad_groups(customer_id=CID, operations=[ag_op])
        ag_rn = ag_res.results[0].resource_name
        print(f" -> Created Ad Group: {ag_rn}")

        # Create RSA Ad
        ad_op = client.get_type("AdGroupAdOperation")
        aga = ad_op.create
        aga.ad_group = ag_rn
        aga.status = client.enums.AdGroupAdStatusEnum.PAUSED
        aga.ad.final_urls.append(final_url)

        for h in headlines:
            hl = client.get_type("AdTextAsset")
            hl.text = h
            aga.ad.responsive_search_ad.headlines.append(hl)

        for d in descriptions:
            dl = client.get_type("AdTextAsset")
            dl.text = d
            aga.ad.responsive_search_ad.descriptions.append(dl)

        aga_res = aga_svc.mutate_ad_group_ads(customer_id=CID, operations=[ad_op])
        ad_rn = aga_res.results[0].resource_name
        print(f" -> Created RSA Ad: {ad_rn}")

        # Add Keywords (Phrase and Exact)
        kw_ops = []
        for kw_str in keywords:
            clean_kw = kw_str.strip()
            op = client.get_type("AdGroupCriterionOperation")
            crit = op.create
            crit.ad_group = ag_rn
            crit.status = client.enums.AdGroupCriterionStatusEnum.ENABLED

            if clean_kw.startswith("[") and clean_kw.endswith("]"):
                crit.keyword.text = clean_kw[1:-1]
                crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.EXACT
            elif clean_kw.startswith('"') and clean_kw.endswith('"'):
                crit.keyword.text = clean_kw[1:-1]
                crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.PHRASE
            else:
                crit.keyword.text = clean_kw
                crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.PHRASE
            kw_ops.append(op)

        if kw_ops:
            kw_res = agc_svc.mutate_ad_group_criteria(customer_id=CID, operations=kw_ops)
            print(f" -> Added {len(kw_res.results)} keywords")

        # Add Ad Group Negative Keywords
        neg_ops = []
        for neg_str in negatives:
            clean_neg = neg_str.strip()
            op = client.get_type("AdGroupCriterionOperation")
            crit = op.create
            crit.ad_group = ag_rn
            crit.negative = True
            crit.keyword.text = clean_neg
            crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.BROAD
            neg_ops.append(op)

        if neg_ops:
            neg_res = agc_svc.mutate_ad_group_criteria(customer_id=CID, operations=neg_ops)
            print(f" -> Added {len(neg_res.results)} ad group negative keywords")

        created_groups.append({
            "name": ag_name,
            "resource_name": ag_rn,
            "ad_resource_name": ad_rn,
            "keywords_count": len(kw_ops),
            "negative_keywords_count": len(neg_ops),
        })
        time.sleep(2)

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign_resource_name": camp_rn,
        "campaign_name": "AS | LP | Google | Search | Core Services",
        "budget_daily": 20.0,
        "default_cpc": 4.0,
        "bidding_strategy": "Maximize Conversions",
        "geo": "United States (2840)",
        "status": "PAUSED",
        "ad_groups": created_groups,
    }

    out_file = Path("launches/love-prevails/google_search_live_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")

    run_log = RUNS / f"{date.today().isoformat()}-love-prevails-google-search-live.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Love Prevails Google Search Live Build\n\n"
        f"- Customer ID: `{CID}`\n"
        f"- Campaign: `{camp_rn}` (PAUSED)\n"
        f"- Budget: $20.00/day | Default CPC: $4.00\n"
        f"- Bidding Strategy: Maximize Conversions\n"
        f"- Geo: United States nationwide (`geoTargetConstants/2840`)\n"
        f"- Total Ad Groups: {len(created_groups)}\n"
        f"- Confirmed: Mitchell Clarke (triple-confirmed)\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
