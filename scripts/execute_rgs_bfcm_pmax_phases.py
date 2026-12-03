#!/usr/bin/env python3
"""Add paused Black Friday and Cyber Monday asset groups to RGS Promos PMax.

All new groups stay in campaign 24001202128. The existing Coming Soon group
is renamed so Mitchell can target each phase with an Ads Script. Budget,
asset groups 10 and 20, and campaign negatives are left unchanged.
"""
from __future__ import annotations

import sys
from pathlib import Path

from google.ads.googleads.errors import GoogleAdsException

sys.path.insert(0, str(Path(__file__).resolve().parent))
from execute_rgs_bfcm_pmax_asset_group import (
    AUDIENCE_NAME,
    CID,
    DESCS,
    HEADLINES,
    LOGIN_MCC,
    LONGS,
    THEMES,
    image_asset,
    link,
    text_asset,
)
from gads_client import build_client, gaql

CAMP_RN = f"customers/{CID}/campaigns/24001202128"
COMING_SOON = f"customers/{CID}/assetGroups/6777711053"
SALE_URL = "https://www.radiatorgrillstore.com/black-friday-cyber-monday-sale?Category=All"
ROOT = Path("/tmp/rgs-bfcm")

GROUPS = [
    {
        "name": "BFCM | Black Friday",
        "images": [
            ("MARKETING_IMAGE", "bf10-1920-191.png", "RGS BFCM Black Friday 10pct 1.91"),
            ("SQUARE_MARKETING_IMAGE", "bf10-1080.png", "RGS BFCM Black Friday 10pct 1x1"),
            ("PORTRAIT_MARKETING_IMAGE", "bf10-1350.png", "RGS BFCM Black Friday 10pct 4x5"),
            ("TALL_PORTRAIT_MARKETING_IMAGE", "bf10-916.png", "RGS BFCM Black Friday 10pct 9x16"),
            ("MARKETING_IMAGE", "bf20-1920-191.png", "RGS BFCM Black Friday 20pct 1.91"),
            ("SQUARE_MARKETING_IMAGE", "bf20-1080.png", "RGS BFCM Black Friday 20pct 1x1"),
            ("PORTRAIT_MARKETING_IMAGE", "bf20-1350.png", "RGS BFCM Black Friday 20pct 4x5"),
            ("TALL_PORTRAIT_MARKETING_IMAGE", "bf20-916.png", "RGS BFCM Black Friday 20pct 9x16"),
        ],
    },
    {
        "name": "BFCM | Cyber Monday",
        "images": [
            ("MARKETING_IMAGE", "cm-1920-191.png", "RGS BFCM Cyber Monday 1.91"),
            ("SQUARE_MARKETING_IMAGE", "cm-1080.png", "RGS BFCM Cyber Monday 1x1"),
            ("PORTRAIT_MARKETING_IMAGE", "cm-1350.png", "RGS BFCM Cyber Monday 4x5"),
            ("TALL_PORTRAIT_MARKETING_IMAGE", "cm-916.png", "RGS BFCM Cyber Monday 9x16"),
        ],
    },
]


def die(ex: GoogleAdsException) -> None:
    print("GoogleAdsException")
    for err in ex.failure.errors:
        print(err.message)
    raise SystemExit(1)


def rename_coming_soon(client) -> None:
    rows = gaql(
        client,
        CID,
        "SELECT asset_group.name, asset_group.status FROM asset_group "
        f"WHERE asset_group.resource_name = '{COMING_SOON}'",
    )
    if not rows:
        raise SystemExit(f"Coming Soon asset group missing: {COMING_SOON}")
    current = rows[0].asset_group.name
    if current == "BFCM | Coming Soon":
        print(f"Already named {current}")
        return
    svc = client.get_service("AssetGroupService")
    op = client.get_type("AssetGroupOperation")
    op.update.resource_name = COMING_SOON
    op.update.name = "BFCM | Coming Soon"
    op.update_mask.paths.append("name")
    svc.mutate_asset_groups(customer_id=CID, operations=[op])
    print(f"Renamed {current!r} -> BFCM | Coming Soon")


def find_group(client, name: str) -> str | None:
    safe = name.replace("'", "\\'")
    rows = gaql(
        client,
        CID,
        "SELECT asset_group.resource_name FROM asset_group "
        f"WHERE campaign.resource_name = '{CAMP_RN}' "
        f"AND asset_group.name = '{safe}' AND asset_group.status != 'REMOVED'",
    )
    return rows[0].asset_group.resource_name if rows else None


def create_group(client, spec: dict) -> str:
    found = find_group(client, spec["name"])
    if found:
        print(f"Reusing {spec['name']} {found}")
        return found
    images = []
    for field, filename, asset_name in spec["images"]:
        if field == "TALL_PORTRAIT_MARKETING_IMAGE" and not hasattr(
            client.enums.AssetFieldTypeEnum, "TALL_PORTRAIT_MARKETING_IMAGE"
        ):
            continue
        images.append((field, image_asset(client, ROOT / filename, asset_name)))
    texts = [("HEADLINE", text_asset(client, t)) for t in HEADLINES]
    texts += [("LONG_HEADLINE", text_asset(client, t)) for t in LONGS]
    texts += [("DESCRIPTION", text_asset(client, t)) for t in DESCS]
    temp = f"customers/{CID}/assetGroups/-1"
    gas = client.get_service("GoogleAdsService")
    ops = []
    ag_op = client.get_type("MutateOperation")
    ag = ag_op.asset_group_operation.create
    ag.resource_name = temp
    ag.name = spec["name"]
    ag.campaign = CAMP_RN
    ag.status = client.enums.AssetGroupStatusEnum.PAUSED
    ag.final_urls.append(SALE_URL)
    ops.append(ag_op)
    for field, rn in texts + images:
        link(client, ops, temp, rn, field)
    try:
        resp = gas.mutate(customer_id=CID, mutate_operations=ops)
    except GoogleAdsException as ex:
        die(ex)
    for result in resp.mutate_operation_responses:
        rn = result.asset_group_result.resource_name
        if rn:
            print(f"Created {spec['name']} {rn} PAUSED")
            return rn
    raise SystemExit(f"No resource name for {spec['name']}")


def themes(client, ag_rn: str) -> None:
    existing = gaql(
        client,
        CID,
        "SELECT asset_group_signal.search_theme.text FROM asset_group_signal "
        f"WHERE asset_group.resource_name = '{ag_rn}'",
    )
    have = {row.asset_group_signal.search_theme.text for row in existing}
    svc = client.get_service("AssetGroupSignalService")
    ok = 0
    for theme in THEMES[:50]:
        if theme in have:
            ok += 1
            continue
        op = client.get_type("AssetGroupSignalOperation")
        op.create.asset_group = ag_rn
        op.create.search_theme.text = theme[:80]
        try:
            svc.mutate_asset_group_signals(customer_id=CID, operations=[op])
            ok += 1
        except GoogleAdsException as ex:
            msg = ex.failure.errors[0].message if ex.failure.errors else str(ex)
            print(f"Skip theme {theme}: {msg}")
    print(f"Search themes on {ag_rn}: {ok}")


def audience(client, ag_rn: str) -> None:
    rows = gaql(
        client,
        CID,
        "SELECT asset_group_signal.audience.audience FROM asset_group_signal "
        f"WHERE asset_group.resource_name = '{ag_rn}' "
        "AND asset_group_signal.audience.audience IS NOT NULL",
    )
    if rows:
        print(f"Audience already on {ag_rn}")
        return
    found = gaql(
        client,
        CID,
        "SELECT audience.resource_name FROM audience "
        f"WHERE audience.name = '{AUDIENCE_NAME}'",
    )
    if not found:
        raise SystemExit(f"Audience {AUDIENCE_NAME} is missing")
    rn = found[0].audience.resource_name
    sig = client.get_service("AssetGroupSignalService")
    op = client.get_type("AssetGroupSignalOperation")
    op.create.asset_group = ag_rn
    op.create.audience.audience = rn
    try:
        sig.mutate_asset_group_signals(customer_id=CID, operations=[op])
        print(f"Audience signal {rn} on {ag_rn}")
    except GoogleAdsException as ex:
        die(ex)


def main() -> None:
    client = build_client(LOGIN_MCC)
    rename_coming_soon(client)
    for spec in GROUPS:
        ag_rn = create_group(client, spec)
        themes(client, ag_rn)
        audience(client, ag_rn)
    print("DONE")


if __name__ == "__main__":
    main()
