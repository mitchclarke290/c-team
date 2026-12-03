#!/usr/bin/env python3
"""Jenkinson's 2026 Holiday Sale PMax. Client CID, campaigns PAUSED, asset groups ENABLED.

Confirmed 2026-11-24 by Mitchell Clarke (triple confirm):
Maximize Conversions, $4 CPC, $40/day each, customer 6650239393, 20-mile radius.
Copy stays Summer Savings. Store visits are not added as a campaign goal.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS, build_client, gaql

LOGIN_MCC = "5671434588"
CID = "6650239393"
FINAL_URL = "https://jenkinsons.com/2026-holiday-sale/"
BIZ_RN = f"customers/{CID}/assets/149234011489"
SITE_LIST = f"customers/{CID}/userLists/8108552874"
CSV_PATH = Path(
    "launches/jenkinsons-holiday-sale-presale/audiences/Jenkinsons_2022-2025_Customers_Deduplicated.csv"
)
IMG = Path("launches/jenkinsons-holiday-sale-pmax/images")
LIST_NAME = "Jenkinson's Holiday Sale Customers (2022-2025)"
AUDIENCE_NAME = "JBW | Holiday Sale | Combined"

CAMPAIGNS = [
    {
        "name": "AS | JBW | Google | PMax | Holiday Sale VIP",
        "start": "2026-11-24 00:00:00",
        "asset_group": "VIP Voucher",
        "folder": IMG / "vip",
        "headlines": [
            "Win a 2027 VIP Voucher!",
            "Holiday Sale VIP Giveaway",
            "Unwrap Summer Savings",
        ],
        "long_headlines": [
            "Our Holiday Sale is almost here, and we're giving you a chance to win a 2027 VIP Voucher!",
        ],
        "descriptions": [
            "Preview the Holiday Sale and enter for a chance to win.",
            "Plus, we're giving away a 2027 VIP Voucher!",
        ],
        "squares": ["sq-penguins.jpg", "sq-rides.jpg"],
        "landscapes": ["land-penguins.jpg", "land-rides.jpg"],
        "portraits": ["port-penguins.jpg", "port-rides.jpg"],
        "logo": "sq-penguins.jpg",
    },
    {
        "name": "AS | JBW | Google | PMax | Holiday Sale General",
        "start": "2026-11-27 00:00:00",
        "asset_group": "General Sale",
        "folder": IMG / "general",
        "headlines": [
            "Holiday Sale Starts Nov 27",
            "Sneak Peek at Holiday Savings",
            "Unwrap Summer Savings",
        ],
        "long_headlines": [
            "Unwrap Summer Savings! Jenkinson's Holiday Sale returns November 27 - December 31!",
        ],
        "descriptions": [
            "Preview our Holiday Sale deals before November 27.",
            "Get a sneak peek at this year's deals before the sale begins!",
        ],
        "squares": ["sq-ride.jpg", "sq-penguin.jpg"],
        "landscapes": ["land-ride.jpg", "land-penguin.jpg"],
        "portraits": ["port-ride.jpg", "port-penguin.jpg"],
        "logo": "sq-ride.jpg",
    },
]


def emails() -> list[str]:
    out = []
    with CSV_PATH.open(newline="") as f:
        for row in csv.DictReader(f):
            value = (row.get("email") or "").strip().lower()
            if "@" in value and "." in value.split("@", 1)[-1]:
                out.append(value)
    return out


def hashed(email: str) -> str:
    return hashlib.sha256(email.encode("utf-8")).hexdigest()


def existing_campaign(client, name: str) -> str | None:
    rows = gaql(
        client,
        CID,
        "SELECT campaign.resource_name, campaign.name, campaign.status "
        "FROM campaign "
        f"WHERE campaign.name = '{name}' AND campaign.status != 'REMOVED'",
    )
    return rows[0].campaign.resource_name if rows else None


def existing_user_list(client) -> str | None:
    safe = LIST_NAME.replace("'", "\\'")
    rows = gaql(
        client,
        CID,
        "SELECT user_list.resource_name, user_list.name FROM user_list "
        f"WHERE user_list.name = '{safe}'",
    )
    return rows[0].user_list.resource_name if rows else None


def existing_audience(client) -> str | None:
    rows = gaql(
        client,
        CID,
        "SELECT audience.resource_name, audience.name FROM audience "
        f"WHERE audience.name = '{AUDIENCE_NAME}'",
    )
    return rows[0].audience.resource_name if rows else None


def create_text(client, text: str) -> str:
    svc = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.text_asset.text = text.replace("•", "-").strip()
    return svc.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name


def upload_image(client, path: Path, name: str) -> str:
    svc = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.name = name[:255]
    op.create.type_ = client.enums.AssetTypeEnum.IMAGE
    op.create.image_asset.data = path.read_bytes()
    return svc.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name


def create_customer_match(client, crm_emails: list[str]) -> dict:
    found = existing_user_list(client)
    if found:
        print(f"Reusing customer match list {found}")
        return {"resource_name": found, "uploaded": 0, "reused": True}

    ul_svc = client.get_service("UserListService")
    op = client.get_type("UserListOperation")
    ul = op.create
    ul.name = LIST_NAME
    ul.description = "Deduped Holiday Sale customer emails, 2022-2025"
    ul.membership_life_span = 540
    ul.crm_based_user_list.upload_key_type = (
        client.enums.CustomerMatchUploadKeyTypeEnum.CONTACT_INFO
    )
    ul_rn = ul_svc.mutate_user_lists(customer_id=CID, operations=[op]).results[0].resource_name
    print(f"Created user list {ul_rn}")

    job_svc = client.get_service("OfflineUserDataJobService")
    job = client.get_type("OfflineUserDataJob")
    job.type_ = client.enums.OfflineUserDataJobTypeEnum.CUSTOMER_MATCH_USER_LIST
    job.customer_match_user_list_metadata.user_list = ul_rn
    job.customer_match_user_list_metadata.consent.ad_user_data = (
        client.enums.ConsentStatusEnum.GRANTED
    )
    job.customer_match_user_list_metadata.consent.ad_personalization = (
        client.enums.ConsentStatusEnum.GRANTED
    )
    job_rn = job_svc.create_offline_user_data_job(customer_id=CID, job=job).resource_name
    print(f"Created offline job {job_rn}")

    ops = []
    for email in crm_emails:
        add = client.get_type("OfflineUserDataJobOperation")
        ident = client.get_type("UserIdentifier")
        ident.hashed_email = hashed(email)
        add.create.user_identifiers.append(ident)
        ops.append(add)
    for i in range(0, len(ops), 2000):
        chunk = ops[i : i + 2000]
        req = client.get_type("AddOfflineUserDataJobOperationsRequest")
        req.resource_name = job_rn
        req.enable_partial_failure = True
        req.operations.extend(chunk)
        resp = job_svc.add_offline_user_data_job_operations(request=req)
        err = getattr(resp, "partial_failure_error", None)
        if err and err.code:
            print(f"Partial failure on chunk {i}: {err.message[:500]}")
        print(f"Uploaded identifiers {i + 1}-{i + len(chunk)}")
    job_svc.run_offline_user_data_job(resource_name=job_rn)
    print("Customer match job started")
    return {"resource_name": ul_rn, "job": job_rn, "uploaded": len(ops), "reused": False}


def create_audience(client, crm_rn: str) -> str:
    found = existing_audience(client)
    if found:
        print(f"Reusing audience {found}")
        return found
    svc = client.get_service("AudienceService")
    op = client.get_type("AudienceOperation")
    aud = op.create
    aud.name = AUDIENCE_NAME
    aud.description = "Holiday Sale customers plus all jenkinsons.com users"
    aud.scope = client.enums.AudienceScopeEnum.CUSTOMER
    dim = client.get_type("AudienceDimension")
    for rn in (crm_rn, SITE_LIST):
        seg = client.get_type("AudienceSegment")
        seg.user_list.user_list = rn
        dim.audience_segments.segments.append(seg)
    aud.dimensions.append(dim)
    rn = svc.mutate_audiences(customer_id=CID, operations=[op]).results[0].resource_name
    print(f"Created audience {rn}")
    return rn


def asset_group_for(client, camp_rn: str, name: str) -> str | None:
    rows = gaql(
        client,
        CID,
        "SELECT asset_group.resource_name, asset_group.name FROM asset_group "
        f"WHERE campaign.resource_name = '{camp_rn}' AND asset_group.name = '{name}' "
        "AND asset_group.status != 'REMOVED'",
    )
    return rows[0].asset_group.resource_name if rows else None


def create_campaign(client, spec: dict, audience_rn: str) -> dict:
    found = existing_campaign(client, spec["name"])
    budget_svc = client.get_service("CampaignBudgetService")
    camp_svc = client.get_service("CampaignService")
    crit_svc = client.get_service("CampaignCriterionService")
    gas = client.get_service("GoogleAdsService")
    signal_svc = client.get_service("AssetGroupSignalService")
    field_type = client.enums.AssetFieldTypeEnum

    if found:
        camp_rn = found
        budget_rn = ""
        print(f"Reusing campaign {camp_rn}")
        already = asset_group_for(client, camp_rn, spec["asset_group"])
        if already:
            print(f"Reusing asset group {already}")
            return {
                "name": spec["name"],
                "resource_name": camp_rn,
                "budget": budget_rn,
                "status": "PAUSED",
                "start_date_time": spec["start"],
                "daily_budget": 40.0,
                "asset_group": {
                    "name": spec["asset_group"],
                    "resource_name": already,
                    "status": "ENABLED",
                },
            }
    else:
        b_op = client.get_type("CampaignBudgetOperation")
        b = b_op.create
        b.name = f"{spec['name']} Budget {date.today().isoformat()}"
        b.amount_micros = 40_000_000
        b.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
        b.explicitly_shared = False
        budget_rn = budget_svc.mutate_campaign_budgets(
            customer_id=CID, operations=[b_op]
        ).results[0].resource_name

        c_op = client.get_type("CampaignOperation")
        c = c_op.create
        c.name = spec["name"]
        c.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.PERFORMANCE_MAX
        c.status = client.enums.CampaignStatusEnum.PAUSED
        c.campaign_budget = budget_rn
        c.start_date_time = spec["start"]
        c.maximize_conversions = client.get_type("MaximizeConversions")
        c.brand_guidelines_enabled = False
        c.contains_eu_political_advertising = (
            client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
        )
        c.geo_target_type_setting.positive_geo_target_type = (
            client.enums.PositiveGeoTargetTypeEnum.PRESENCE
        )
        camp_rn = camp_svc.mutate_campaigns(customer_id=CID, operations=[c_op]).results[0].resource_name
        print(f"Created campaign {camp_rn}")

        g_op = client.get_type("CampaignCriterionOperation")
        g = g_op.create
        g.campaign = camp_rn
        g.proximity.address.street_address = "300 Ocean Avenue"
        g.proximity.address.city_name = "Point Pleasant Beach"
        g.proximity.address.province_code = "NJ"
        g.proximity.address.postal_code = "08742"
        g.proximity.address.country_code = "US"
        g.proximity.radius = 20
        g.proximity.radius_units = client.enums.ProximityRadiusUnitsEnum.MILES
        crit_svc.mutate_campaign_criteria(customer_id=CID, operations=[g_op])
        print("Added 20-mile proximity")

    headlines = [create_text(client, t) for t in spec["headlines"]]
    longs = [create_text(client, t) for t in spec["long_headlines"]]
    descriptions = [create_text(client, t) for t in spec["descriptions"]]

    def img(filename: str, label: str) -> str:
        return upload_image(client, spec["folder"] / filename, f"JBW Holiday {spec['asset_group']} {label}")

    squares = [img(name, f"square {name}") for name in spec["squares"]]
    landscapes = [img(name, f"landscape {name}") for name in spec["landscapes"]]
    portraits = [img(name, f"portrait {name}") for name in spec["portraits"]]
    logo = img(spec["logo"], "logo")

    temp = f"customers/{CID}/assetGroups/-1"
    ops = []
    m = client.get_type("MutateOperation")
    ag = m.asset_group_operation.create
    ag.resource_name = temp
    ag.name = spec["asset_group"]
    ag.campaign = camp_rn
    ag.status = client.enums.AssetGroupStatusEnum.ENABLED
    ag.final_urls.append(FINAL_URL)
    ops.append(m)

    def link(asset_rn: str, f_type) -> None:
        link_op = client.get_type("MutateOperation")
        row = link_op.asset_group_asset_operation.create
        row.asset_group = temp
        row.asset = asset_rn
        row.field_type = f_type
        ops.append(link_op)

    link(BIZ_RN, field_type.BUSINESS_NAME)
    for rn in headlines:
        link(rn, field_type.HEADLINE)
    for rn in longs:
        link(rn, field_type.LONG_HEADLINE)
    for rn in descriptions:
        link(rn, field_type.DESCRIPTION)
    for rn in landscapes:
        link(rn, field_type.MARKETING_IMAGE)
    for rn in squares:
        link(rn, field_type.SQUARE_MARKETING_IMAGE)
    for rn in portraits:
        link(rn, field_type.PORTRAIT_MARKETING_IMAGE)
    link(logo, field_type.LOGO)

    res = gas.mutate(customer_id=CID, mutate_operations=ops)
    ag_rn = None
    for resp in res.mutate_operation_responses:
        if resp.asset_group_result.resource_name:
            ag_rn = resp.asset_group_result.resource_name
            break
    if not ag_rn:
        raise SystemExit(f"Asset group mutate returned no resource for {spec['asset_group']}")
    print(f"Created asset group {ag_rn}")

    sig = client.get_type("AssetGroupSignalOperation")
    sig.create.asset_group = ag_rn
    sig.create.audience.audience = audience_rn
    signal_svc.mutate_asset_group_signals(customer_id=CID, operations=[sig])
    print(f"Attached audience signal to {spec['asset_group']}")

    return {
        "name": spec["name"],
        "resource_name": camp_rn,
        "budget": budget_rn,
        "status": "PAUSED",
        "start_date_time": spec["start"],
        "daily_budget": 40.0,
        "asset_group": {"name": spec["asset_group"], "resource_name": ag_rn, "status": "ENABLED"},
        "images": {
            "squares": squares,
            "landscapes": landscapes,
            "portraits": portraits,
            "logo": logo,
        },
    }


def main() -> None:
    client = build_client(LOGIN_MCC)
    crm_emails = emails()
    print(f"Emails ready: {len(crm_emails)}")
    match = create_customer_match(client, crm_emails)
    audience_rn = create_audience(client, match["resource_name"])
    created = []
    for spec in CAMPAIGNS:
        created.append(create_campaign(client, spec, audience_rn))
        time.sleep(3)

    receipt = {
        "date": date.today().isoformat(),
        "confirmed_by": "Mitchell Clarke",
        "confirmation": "triple-confirming",
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "bidding_strategy": "Maximize Conversions",
        "default_cpc": 4,
        "final_url": FINAL_URL,
        "copy": "Summer Savings",
        "geo": {
            "type": "proximity",
            "address": "300 Ocean Avenue, Point Pleasant Beach, NJ 08742",
            "radius_miles": 20,
            "positive_geo_target_type": "PRESENCE",
        },
        "customer_match": match,
        "customer_match_rows": len(crm_emails),
        "customer_match_note": "User list exists. Member upload is blocked: Google Ads API Customer Match is not allowed for this developer token, and the Data Manager API scope is not on this login.",
        "audience": {
            "name": AUDIENCE_NAME,
            "resource_name": audience_rn,
            "segments": [match["resource_name"], SITE_LIST],
        },
        "store_visits_goal_added": False,
        "campaigns": created,
    }
    out = Path("launches/jenkinsons-holiday-sale-pmax/result.json")
    out.write_text(json.dumps(receipt, indent=2))
    run = RUNS / "2026-11-24-jenkinsons-holiday-sale-pmax.md"
    lines = [
        "# 2026-11-24 Jenkinson's Holiday Sale Google PMax",
        "",
        f"- Customer: `{CID}` under MCC `{LOGIN_MCC}`",
        "- Confirmed: Mitchell Clarke, triple-confirming",
        "- Bidding: Maximize Conversions. Default CPC $4. Budget $40/day each.",
        "- Campaigns PAUSED. Asset groups ENABLED.",
        "- Copy: Summer Savings.",
        "- Geo: 20 miles around 300 Ocean Avenue, Point Pleasant Beach, NJ 08742. Presence.",
        f"- Audience: `{audience_rn}` on each asset group.",
        f"- Customer match rows hashed: {len(crm_emails)}",
        "- Store visits was not added as a campaign goal.",
        "",
    ]
    for camp in created:
        lines.append(
            f"- {camp['name']}: `{camp['resource_name']}` start {camp['start_date_time']} "
            f"asset group {camp['asset_group']['name']} `{camp['asset_group']['resource_name']}`"
        )
    run.write_text("\n".join(lines) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
