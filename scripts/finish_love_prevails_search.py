#!/usr/bin/env python3
"""
Finish Love Prevails Google Search Campaign Build:
Account: Love Prevails (7784742160 under Prod MCC 5671434588)
Campaign: customers/7784742160/campaigns/24461875111 (AS | LP | Google | Search | Core Services)
Budget: $20.00/day
Bidding: Maximize Conversions
Status: PAUSED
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
CAMP_RN = "customers/7784742160/campaigns/24461875111"
AG1_RN = "customers/7784742160/adGroups/202673952472"


def add_keywords_with_exemption(client, cid: str, ag_rn: str, keywords: list[str]) -> list[str]:
    agc_svc = client.get_service("AdGroupCriterionService")
    created_rns = []

    for kw_str in keywords:
        clean_kw = kw_str.strip()
        op = client.get_type("AdGroupCriterionOperation")
        crit = op.create
        crit.ad_group = ag_rn
        crit.status = client.enums.AdGroupCriterionStatusEnum.ENABLED

        if clean_kw.startswith("[") and clean_kw.endswith("]"):
            raw_text = clean_kw[1:-1]
            crit.keyword.text = raw_text
            crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.EXACT
        elif clean_kw.startswith('"') and clean_kw.endswith('"'):
            raw_text = clean_kw[1:-1]
            crit.keyword.text = raw_text
            crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.PHRASE
        else:
            raw_text = clean_kw
            crit.keyword.text = raw_text
            crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.PHRASE

        # Try without exemption first, if policy error, retry with exemption
        try:
            res = agc_svc.mutate_ad_group_criteria(customer_id=cid, operations=[op])
            created_rns.append(res.results[0].resource_name)
        except Exception as e:
            err_str = str(e)
            if "ADDICTION_SERVICES" in err_str or "POLICY_ERROR" in err_str:
                # Add exemption
                key = client.get_type("PolicyViolationKey")
                key.policy_name = "ADDICTION_SERVICES"
                key.violating_text = raw_text
                op.exempt_policy_violation_keys.append(key)
                try:
                    res = agc_svc.mutate_ad_group_criteria(customer_id=cid, operations=[op])
                    created_rns.append(res.results[0].resource_name)
                except Exception as e2:
                    print(f"    Failed keyword '{raw_text}' even with exemption: {e2}")
            else:
                print(f"    Failed keyword '{raw_text}': {e}")
        time.sleep(0.1)

    return created_rns


def add_negatives(client, cid: str, ag_rn: str, negatives: list[str]) -> list[str]:
    agc_svc = client.get_service("AdGroupCriterionService")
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

    if not neg_ops:
        return []
    res = agc_svc.mutate_ad_group_criteria(customer_id=cid, operations=neg_ops)
    return [r.resource_name for r in res.results]


def main():
    print(f"=== FINISHING LOVE PREVAILS SEARCH CAMPAIGN {CAMP_RN} ===")
    client = build_client(LOGIN_MCC)
    ag_svc = client.get_service("AdGroupService")
    aga_svc = client.get_service("AdGroupAdService")

    plan_path = Path("launches/love-prevails/plan.json")
    plan_data = json.loads(plan_path.read_text())
    ad_groups = plan_data["campaign"]["ad_groups"]

    # 1. Complete Ad Group 1 (keywords and negatives)
    ag1_data = ad_groups[0]
    print(f"\nCompleting Ad Group 1: {ag1_data['name']} ({AG1_RN})...")
    kws1 = add_keywords_with_exemption(client, CID, AG1_RN, ag1_data["keywords"])
    print(f" -> Added {len(kws1)} keywords to AG1")
    negs1 = add_negatives(client, CID, AG1_RN, ag1_data["negative_keywords"])
    print(f" -> Added {len(negs1)} negatives to AG1")

    created_groups = [
        {
            "name": ag1_data["name"],
            "resource_name": AG1_RN,
            "keywords_count": len(kws1),
            "negative_keywords_count": len(negs1),
        }
    ]

    # 2. Build Ad Group 2 and Ad Group 3
    for ag_data in ad_groups[1:]:
        ag_name = ag_data["name"]
        final_url = ag_data["final_urls"][0]
        headlines = ag_data["headlines"][:15]
        descriptions = ag_data["descriptions"][:4]
        keywords = ag_data["keywords"]
        negatives = ag_data["negative_keywords"]

        print(f"\nBuilding Ad Group: {ag_name}...")
        ag_op = client.get_type("AdGroupOperation")
        ag = ag_op.create
        ag.name = ag_name
        ag.campaign = CAMP_RN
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

        # Add Keywords
        kws = add_keywords_with_exemption(client, CID, ag_rn, keywords)
        print(f" -> Added {len(kws)} keywords")

        # Add Negatives
        negs = add_negatives(client, CID, ag_rn, negatives)
        print(f" -> Added {len(negs)} negatives")

        created_groups.append({
            "name": ag_name,
            "resource_name": ag_rn,
            "ad_resource_name": ad_rn,
            "keywords_count": len(kws),
            "negative_keywords_count": len(negs),
        })
        time.sleep(2)

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign_resource_name": CAMP_RN,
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
        f"- Campaign: `{CAMP_RN}` (PAUSED)\n"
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
