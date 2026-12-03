#!/usr/bin/env python3
"""Add a paused BFCM asset group to the live RGS Promos PMax campaign.

Mitchell 2026-11-25:
- Leave the Promos budget at $25/day.
- Final URL is the coming-soon page until November 27.
- The new asset group is created PAUSED.
- Creative is the Coming Soon set in the static Drive folder.
"""
from __future__ import annotations

import sys
from pathlib import Path

from google.ads.googleads.errors import GoogleAdsException

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import build_client, gaql

LOGIN_MCC = "5671434588"
CID = "4034708842"
CAMP_RN = f"customers/{CID}/campaigns/24001202128"
AG_NAME = "BFCM Sale Shoppers"
FINAL_URL = "https://www.radiatorgrillstore.com/coming-soon"
BUSINESS_NAME = f"customers/{CID}/assets/1631291206"
LOGO = f"customers/{CID}/assets/384129108926"
ROOT = Path("/tmp/rgs-bfcm")

HEADLINES = [
    "Sale Runs Nov 27-30",
    "C8 Radiator Grille Mesh",
    "10% Off Radiator Grilles",
    "Factory-Look Grille Mesh",
    "Porsche Radiator Grilles",
    "20% Off C8 Diffusers",
    "Less Window-Down Buffeting",
    "10% Off Z06 Cover",
    "10% Off 992.1 Fins",
    "20% Off C8 T-Shirts",
    "Track-Tested Grille Mesh",
    "Shop Vehicle-Specific Mesh",
    "Before The Next Gravel Road",
    "Keep Your Car's Factory Look",
    "Shop Black Friday Sale",
]
LONGS = [
    "Save 10% on Grilles, 992.1 Fins, and the C8 Z06 Carbon Engine Cover Through November 30",
    "Save 20% on C8 Wind Diffusers and T-Shirts from November 27 Through November 30",
    "Radiator Grilles Are 10% Off November 27 Through November 30 at Radiator Grille Store",
    "C8 Wind Diffusers Are 20% Off Through November 30, With a No-Drill VHB Install",
    "The C8 Z06 Carbon Engine Cover Is 10% Off from November 27 Through November 30",
]
DESCS = [
    "Save 10% on grilles, 992.1 fins, and the C8 Z06 carbon cover through Nov 30.",
    "Save 20% on C8 wind diffusers and T-shirts from November 27 through November 30.",
    "Radiator grilles are 10% off Nov 27 through Nov 30. Check fitment before you buy.",
    "C8 wind diffusers are 20% off through November 30. No drilling, under five minutes.",
    "The C8 Z06 carbon engine cover is 10% off Nov 27 through Nov 30. No drilling.",
]
THEMES = [
    "black friday corvette parts",
    "cyber monday corvette accessories",
    "black friday porsche parts",
    "cyber monday porsche accessories",
    "corvette black friday sale",
    "porsche black friday sale",
    "bmw black friday car parts",
    "c8 corvette black friday deals",
    "corvette radiator grille sale",
    "porsche radiator grille sale",
    "c8 wind diffuser sale",
    "c8 z06 carbon engine cover sale",
    "corvette grille guard black friday",
    "radiator mesh black friday sale",
    "radiator grille store black friday",
    "radiator grille store sale",
    "rgs black friday sale",
    "c8 corvette radiator grille",
    "c8 stingray radiator guard",
    "c8 z06 radiator screen",
    "c8 e-ray radiator mesh",
    "c8 zr1 radiator grille",
    "corvette radiator stone guard",
    "corvette condenser protection",
    "porsche 911 radiator grille",
    "porsche 992 radiator mesh",
    "porsche 991 radiator screen",
    "porsche 718 radiator grille",
    "porsche 981 radiator mesh",
    "bmw m radiator grille guard",
    "c8 carbon wind diffuser",
    "c8 wind buffeting diffuser",
    "c8 z06 carbon fiber engine cover",
    "992.1 rear diffuser fins",
    "corvette front radiator debris guard",
    "diy corvette radiator grille",
    "c8 corvette front intake mesh",
    "porsche gt3 radiator screen",
    "porsche gt4 side intake screen",
    "macan radiator grille guard",
    "cayenne radiator mesh",
    "bmw g80 radiator guard",
    "c8 front grill screens",
    "porsche 992 radiator grill",
    "porsche 911 grill mesh",
    "992.2 radiator grill",
    "porsche grille mesh",
    "porsche grill screens",
    "bmw m2 radiator guard",
    "c8 radiator screen",
]
INTERESTS = (
    ("91401", "Auto Enthusiasts"),
    ("91400", "Performance & Luxury Vehicle Enthusiasts"),
    ("90700", "Do-It-Yourselfers"),
    ("92502", "Value Shoppers"),
    ("92503", "Bargain Hunters"),
    ("92501", "Luxury Shoppers"),
    ("80468", "Auto Parts & Accessories"),
    ("80108", "Sports Cars"),
    ("80106", "Luxury Vehicles"),
    ("80103", "Coupes"),
    ("80102", "Convertibles"),
    ("80018", "Chevrolet"),
    ("80016", "BMW"),
)
USER_LISTS = (
    "7474136643",
    "6669896035",
    "7472395463",
)
AUDIENCE_NAME = "RGS | BFCM Sale Shoppers"


def die(ex: GoogleAdsException) -> None:
    print("GoogleAdsException")
    for err in ex.failure.errors:
        print(err.message)
        print(err.error_code)
    raise SystemExit(1)


def existing_group(client) -> str | None:
    safe = AG_NAME.replace("'", "\\'")
    rows = gaql(
        client,
        CID,
        "SELECT asset_group.resource_name FROM asset_group "
        f"WHERE campaign.resource_name = '{CAMP_RN}' "
        f"AND asset_group.name = '{safe}' AND asset_group.status != 'REMOVED'",
    )
    return rows[0].asset_group.resource_name if rows else None


def text_asset(client, text: str) -> str:
    svc = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.text_asset.text = text
    return svc.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name


def image_asset(client, path: Path, name: str) -> str:
    svc = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.name = name
    op.create.type_ = client.enums.AssetTypeEnum.IMAGE
    op.create.image_asset.data = path.read_bytes()
    return svc.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name


def link(client, ops, ag_rn, asset_rn, field):
    op = client.get_type("MutateOperation")
    aga = op.asset_group_asset_operation.create
    aga.asset_group = ag_rn
    aga.asset = asset_rn
    aga.field_type = getattr(client.enums.AssetFieldTypeEnum, field)
    ops.append(op)


def create_group(client) -> str:
    found = existing_group(client)
    if found:
        print(f"Reusing {found}")
        return found
    images = {
        "MARKETING_IMAGE": image_asset(client, ROOT / "cs-191.png", "RGS BFCM Coming Soon 1.91"),
        "SQUARE_MARKETING_IMAGE": image_asset(client, ROOT / "cs-1080.png", "RGS BFCM Coming Soon 1x1"),
        "PORTRAIT_MARKETING_IMAGE": image_asset(client, ROOT / "cs-1350.png", "RGS BFCM Coming Soon 4x5"),
    }
    tall = getattr(client.enums.AssetFieldTypeEnum, "TALL_PORTRAIT_MARKETING_IMAGE", None)
    if tall is not None:
        images["TALL_PORTRAIT_MARKETING_IMAGE"] = image_asset(
            client, ROOT / "cs-1920p.png", "RGS BFCM Coming Soon 9x16"
        )
    texts = [("HEADLINE", text_asset(client, t)) for t in HEADLINES]
    texts += [("LONG_HEADLINE", text_asset(client, t)) for t in LONGS]
    texts += [("DESCRIPTION", text_asset(client, t)) for t in DESCS]

    temp = f"customers/{CID}/assetGroups/-1"
    gas = client.get_service("GoogleAdsService")
    ops = []
    ag_op = client.get_type("MutateOperation")
    ag = ag_op.asset_group_operation.create
    ag.resource_name = temp
    ag.name = AG_NAME
    ag.campaign = CAMP_RN
    ag.status = client.enums.AssetGroupStatusEnum.PAUSED
    ag.final_urls.append(FINAL_URL)
    ops.append(ag_op)
    for field, rn in texts + list(images.items()):
        link(client, ops, temp, rn, field)
    link(client, ops, temp, BUSINESS_NAME, "BUSINESS_NAME")
    link(client, ops, temp, LOGO, "LOGO")
    try:
        resp = gas.mutate(customer_id=CID, mutate_operations=ops)
    except GoogleAdsException as ex:
        messages = " ".join(err.message for err in ex.failure.errors)
        if "BUSINESS_NAME" in messages or "LOGO" in messages or "brand" in messages.lower():
            print("Retrying without campaign-level brand assets on the group")
            ops = [op for op in ops if op.asset_group_asset_operation.create.field_type not in (
                client.enums.AssetFieldTypeEnum.BUSINESS_NAME,
                client.enums.AssetFieldTypeEnum.LOGO,
            )]
            try:
                resp = gas.mutate(customer_id=CID, mutate_operations=ops)
            except GoogleAdsException as ex2:
                die(ex2)
        else:
            die(ex)
    for result in resp.mutate_operation_responses:
        rn = result.asset_group_result.resource_name
        if rn:
            print(f"Created {rn} PAUSED")
            return rn
    raise SystemExit("Asset group mutate returned no resource name")


def themes(client, ag_rn: str) -> int:
    svc = client.get_service("AssetGroupSignalService")
    ok = 0
    for theme in THEMES[:50]:
        op = client.get_type("AssetGroupSignalOperation")
        op.create.asset_group = ag_rn
        op.create.search_theme.text = theme[:80]
        try:
            svc.mutate_asset_group_signals(customer_id=CID, operations=[op])
            ok += 1
        except GoogleAdsException as ex:
            msg = ex.failure.errors[0].message if ex.failure.errors else str(ex)
            print(f"Skip theme {theme}: {msg}")
    print(f"Search themes attached {ok}")
    return ok


def audience(client, ag_rn: str) -> str:
    rows = gaql(
        client,
        CID,
        "SELECT audience.resource_name FROM audience "
        f"WHERE audience.name = '{AUDIENCE_NAME}'",
    )
    if rows:
        rn = rows[0].audience.resource_name
    else:
        svc = client.get_service("AudienceService")
        op = client.get_type("AudienceOperation")
        aud = op.create
        aud.name = AUDIENCE_NAME
        aud.scope = client.enums.AudienceScopeEnum.CUSTOMER
        aud.description = "BFCM sale shoppers signal for the Promos PMax asset group"
        segs = client.get_type("AudienceDimension")
        for interest_id, _name in INTERESTS:
            seg = client.get_type("AudienceSegment")
            seg.user_interest.user_interest_category = f"customers/{CID}/userInterests/{interest_id}"
            segs.audience_segments.segments.append(seg)
        for list_id in USER_LISTS:
            seg = client.get_type("AudienceSegment")
            seg.user_list.user_list = f"customers/{CID}/userLists/{list_id}"
            segs.audience_segments.segments.append(seg)
        aud.dimensions.append(segs)
        rn = svc.mutate_audiences(customer_id=CID, operations=[op]).results[0].resource_name
        print(f"Audience {rn}")
    sig = client.get_service("AssetGroupSignalService")
    op = client.get_type("AssetGroupSignalOperation")
    op.create.asset_group = ag_rn
    op.create.audience.audience = rn
    try:
        sig.mutate_asset_group_signals(customer_id=CID, operations=[op])
        print(f"Audience signal {rn}")
    except GoogleAdsException as ex:
        print("Audience signal not attached")
        for err in ex.failure.errors:
            print(err.message)
    return rn


def main() -> None:
    client = build_client(LOGIN_MCC)
    ag_rn = create_group(client)
    themes(client, ag_rn)
    try:
        audience(client, ag_rn)
    except GoogleAdsException as ex:
        print("Audience setup failed")
        for err in ex.failure.errors:
            print(err.message)
    print("DONE", ag_rn)


if __name__ == "__main__":
    main()
