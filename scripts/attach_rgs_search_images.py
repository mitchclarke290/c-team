#!/usr/bin/env python3
"""Link the winter branded Search image extensions that were left off the RSA.

Search ads do not store images on the RSA. They serve as AD_IMAGE assets.
This flight is one offer, so each square and landscape file links at the
ad group and the campaign. Other Drive ratios are not Search-eligible.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from google.ads.googleads.errors import GoogleAdsException

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import build_client, gaql

LOGIN_MCC = "5671434588"
CID = "4034708842"
CAMP_RN = f"customers/{CID}/campaigns/24543633260"
AG_RN = f"customers/{CID}/adGroups/203831166633"
ROOT = Path("/tmp/rgs-images")
FILES = [
    ("RGS Winter Ad 1 1200x1200", ROOT / "ad1-1200.png"),
    ("RGS Winter Ad 1 1200x630", ROOT / "ad1-630.png"),
    ("RGS Winter Ad 2 1200x1200", ROOT / "ad2-1200.png"),
    ("RGS Winter Ad 2 1200x630", ROOT / "ad2-630.png"),
    ("RGS Winter Ad 3 1200x1200", ROOT / "ad3-1200.png"),
    ("RGS Winter Ad 3 1200x630", ROOT / "ad3-630.png"),
    ("RGS Winter Ad 4 1200x1200", ROOT / "ad4-1200.png"),
    ("RGS Winter Ad 4 1200x630", ROOT / "ad4-630.png"),
    ("RGS Winter Ad 5 1200x1200", ROOT / "ad5-1200.png"),
    ("RGS Winter Ad 5 1200x630", ROOT / "ad5-630.png"),
]


def existing_asset(client, name: str) -> str | None:
    safe = name.replace("'", "\\'")
    rows = gaql(
        client,
        CID,
        "SELECT asset.resource_name FROM asset "
        f"WHERE asset.name = '{safe}' AND asset.type = 'IMAGE'",
    )
    return rows[0].asset.resource_name if rows else None


def upload(client, name: str, path: Path) -> str:
    found = existing_asset(client, name)
    if found:
        print(f"Reusing {found} {name}")
        return found
    svc = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.name = name
    op.create.type_ = client.enums.AssetTypeEnum.IMAGE
    op.create.image_asset.data = path.read_bytes()
    rn = svc.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name
    print(f"Uploaded {rn} {name}")
    return rn


def linked(client, resource: str, owner_id: str) -> set[str]:
    if resource == "campaign_asset":
        query = (
            "SELECT campaign.id, campaign_asset.asset, campaign_asset.field_type "
            "FROM campaign_asset "
            f"WHERE campaign.id = {owner_id} AND campaign_asset.field_type = 'AD_IMAGE' "
            "AND campaign_asset.status != 'REMOVED'"
        )
        return {row.campaign_asset.asset for row in gaql(client, CID, query)}
    query = (
        "SELECT ad_group.id, ad_group_asset.asset, ad_group_asset.field_type "
        "FROM ad_group_asset "
        f"WHERE ad_group.id = {owner_id} AND ad_group_asset.field_type = 'AD_IMAGE' "
        "AND ad_group_asset.status != 'REMOVED'"
    )
    return {row.ad_group_asset.asset for row in gaql(client, CID, query)}


def link(client, service_name: str, owner_field: str, owner_rn: str, asset_rn: str, already: set[str]) -> None:
    if asset_rn in already:
        return
    svc = client.get_service(service_name)
    op = client.get_type(service_name.replace("Service", "Operation"))
    op.create.asset = asset_rn
    op.create.field_type = client.enums.AssetFieldTypeEnum.AD_IMAGE
    setattr(op.create, owner_field, owner_rn)
    svc.mutate_campaign_assets(customer_id=CID, operations=[op]) if service_name == "CampaignAssetService" else svc.mutate_ad_group_assets(customer_id=CID, operations=[op])


def main() -> None:
    client = build_client(LOGIN_MCC)
    assets = []
    try:
        for name, path in FILES:
            assets.append((name, upload(client, name, path)))
        camp_have = linked(client, "campaign_asset", "24543633260")
        ag_have = linked(client, "ad_group_asset", "203831166633")
        for name, rn in assets:
            link(client, "CampaignAssetService", "campaign", CAMP_RN, rn, camp_have)
            link(client, "AdGroupAssetService", "ad_group", AG_RN, rn, ag_have)
            print(f"Linked {name}")
    except GoogleAdsException as ex:
        for err in ex.failure.errors:
            print(err.message)
            print(err.error_code)
        sys.exit(1)

    rows = gaql(
        client,
        CID,
        "SELECT ad_group.id, ad_group_asset.asset, ad_group_asset.status, "
        "asset.id, asset.name, asset.image_asset.full_size.width_pixels, "
        "asset.image_asset.full_size.height_pixels "
        "FROM ad_group_asset "
        "WHERE ad_group.id = 203831166633 "
        "AND ad_group_asset.field_type = 'AD_IMAGE' "
        "AND ad_group_asset.status = 'ENABLED'",
    )
    linked_rows = [
        {
            "asset_id": row.asset.id,
            "name": row.asset.name,
            "width": row.asset.image_asset.full_size.width_pixels,
            "height": row.asset.image_asset.full_size.height_pixels,
            "status": row.ad_group_asset.status.name,
        }
        for row in rows
    ]
    print(json.dumps(linked_rows, indent=2))
    print(f"AD_IMAGE count {len(linked_rows)}")
    if not linked_rows:
        sys.exit("QA failed: designated images are still missing")


if __name__ == "__main__":
    main()
