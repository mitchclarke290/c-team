#!/usr/bin/env python3
"""
Complete remaining Asset Groups for ECB Google PMax:
Account: 2837637005 (Eat Clean Bro)
Campaign: customers/2837637005/campaigns/24426659163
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
CID = "2837637005"
CAMP_RN = "customers/2837637005/campaigns/24426659163"
LOGO_ASSET_RN = f"customers/{CID}/assets/103264847127"

# The pre-uploaded image assets from earlier
LANDSCAPE_IMG_RN = "customers/2837637005/assets/436285676386"
SQUARE_IMG_RN = "customers/2837637005/assets/436285676386"  # or another uploaded crop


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
    print(f"=== COMPLETING ECB GOOGLE PMAX ASSET GROUPS ===")
    client = build_client(LOGIN_MCC)
    gas = client.get_service("GoogleAdsService")
    ags_svc = client.get_service("AssetGroupSignalService")
    field_type = client.enums.AssetFieldTypeEnum

    # 1. Attach missing audience signal to Asset Group 2 (6769172269)
    ag2_rn = f"customers/{CID}/assetGroups/6769172269"
    print(f"Attaching audience signal 113679302 to Asset Group 2 ({ag2_rn})...")
    time.sleep(2)
    aud_op = client.get_type("AssetGroupSignalOperation")
    aud_op.create.asset_group = ag2_rn
    aud_op.create.audience.audience = f"customers/{CID}/audiences/113679302"
    try:
        ags_svc.mutate_asset_group_signals(customer_id=CID, operations=[aud_op])
        print(" -> Attached audience signal to Asset Group 2")
    except Exception as e:
        print(f" -> Note on AG2 signal: {e}")

    # 2. Upload image assets
    crop_dir = Path("launches/ecb/creatives")
    sq_imgs = []
    land_imgs = []
    port_imgs = []
    for i in range(1, 4):
        sq_p = crop_dir / f"ecb_busy_{i}_1x1.jpg"
        land_p = crop_dir / f"ecb_busy_{i}_191x100.jpg"
        port_p = crop_dir / f"ecb_busy_{i}_4x5.jpg"
        if sq_p.exists():
            sq_imgs.append(upload_image(client, CID, str(sq_p), f"ECB Busy Season {i} 1x1 B"))
        if land_p.exists():
            land_imgs.append(upload_image(client, CID, str(land_p), f"ECB Busy Season {i} 1.91x1 B"))
        if port_p.exists():
            port_imgs.append(upload_image(client, CID, str(port_p), f"ECB Busy Season {i} 4x5 B"))

    # 3. Create Asset Group 3 and 4
    remaining_segs = [
        {
            "name": "3. Active Health-Conscious Households",
            "url": "https://eatcleanbro.com/",
            "audience_id": "101936622",
            "range": (1118, 1202),
        },
        {
            "name": "4. Best Sellers & Introductory Offer",
            "url": "https://eatcleanbro.com/collections/best-sellers",
            "audience_id": "116926173",
            "range": (1304, 1393),
        },
    ]

    brief_text = Path("launches/ecb/brief.txt").read_text()
    lines = [l.strip() for l in brief_text.split("\n") if l.strip()]
    biz_rn = create_text_asset(client, CID, "Eat Clean Bro")

    for seg in remaining_segs:
        time.sleep(3)
        start, end = seg["range"]
        seg_lines = lines[start:end]

        copy_lines = []
        st_lines = []
        is_st = False

        for l in seg_lines:
            if "Search Themes" in l:
                is_st = True; continue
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

        headlines = [c for c in copy_lines if len(c) <= 30][:15]
        long_headlines = [c for c in copy_lines if 30 < len(c) <= 90 and not c.endswith(".")][:5]
        descriptions = [c for c in copy_lines if c.endswith(".") and len(c) <= 90][:5]

        print(f"\nBuilding Asset Group: {seg['name']}...")
        print(f"  Headlines: {len(headlines)} | Long: {len(long_headlines)} | Desc: {len(descriptions)} | Themes: {len(st_lines[:50])}")

        h_rns = [create_text_asset(client, CID, h) for h in headlines]
        lh_rns = [create_text_asset(client, CID, lh) for lh in long_headlines]
        d_rns = [create_text_asset(client, CID, d) for d in descriptions]

        temp_ag_rn = f"customers/{CID}/assetGroups/-1"
        ops = []

        m_op = client.get_type("MutateOperation")
        ag = m_op.asset_group_operation.create
        ag.resource_name = temp_ag_rn
        ag.name = seg["name"]
        ag.campaign = CAMP_RN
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

        time.sleep(2)
        # Attach Search Themes
        st_ops = []
        for st in st_lines[:50]:
            op = client.get_type("AssetGroupSignalOperation")
            op.create.asset_group = ag_rn
            op.create.search_theme.text = st
            st_ops.append(op)
        if st_ops:
            ags_svc.mutate_asset_group_signals(customer_id=CID, operations=st_ops)
            print(f" -> Attached {len(st_ops)} search themes")

        time.sleep(2)
        # Attach Audience Signal
        aud_op = client.get_type("AssetGroupSignalOperation")
        aud_op.create.asset_group = ag_rn
        aud_op.create.audience.audience = f"customers/{CID}/audiences/{seg['audience_id']}"
        ags_svc.mutate_asset_group_signals(customer_id=CID, operations=[aud_op])
        print(f" -> Attached Audience Signal: {seg['audience_id']}")

    print("\nSUCCESS! All 4 PMax Asset Groups created and configured.")


if __name__ == "__main__":
    main()
