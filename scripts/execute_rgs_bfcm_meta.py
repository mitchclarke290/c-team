#!/usr/bin/env python3
"""Paused RGS BFCM Purchases campaign.

One ad per creative. Vertical, 4:5, square, and horizontal files for that
creative are placement rules on the same ad. Pixel is the one Mitchell named.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import load_token

ACT = "515404955873939"
PAGE_ID = "2133560826904846"
IG_USER_ID = "17841450992303435"
PIXEL_ID = "1079939152827866"
GRAPH = "https://graph.facebook.com/v23.0"
ROOT = Path("/tmp/rgs-bfcm")
COMING_SOON = "https://www.radiatorgrillstore.com/coming-soon"
SALE_URL = "https://www.radiatorgrillstore.com/black-friday-cyber-monday-sale?Category=All"

PRIMARY = [
    "A stone in the wrong place can turn a drive into a repair bill. Radiator grilles are 10% off from November 27 through November 30. Shop the Black Friday collection and check your car's fitment.",
    "Your Corvette or Porsche has a look worth keeping. RGS grille mesh follows the vehicle's lines, and those grilles are 10% off November 27 through November 30. Find your fit in the Black Friday sale.",
    "Windows down in your C8? RGS wind diffusers address the buffeting without cutting or drilling, and both sides install in under five minutes. They are 20% off from November 27 through November 30.",
    "The Corvette C8 Z06 carbon fiber engine cover is 10% off from November 27 through November 30. It is real 2x2 twill with bolt-on hardware and no drilling. See it in the Radiator Grille Store Black Friday sale.",
    "The 992.1 rear diffuser fins are 10% off from November 27 through November 30. They install in seconds with no tools, and the product page lists them as a pre-order. See them in the Black Friday collection.",
]
HEADLINES = [
    "10% Off Radiator Grilles",
    "Grilles 10% Off Nov 27-30",
    "20% Off C8 Wind Diffusers",
    "10% Off The Z06 Cover",
    "20% Off C8 T-Shirts",
]
DESCRIPTIONS = [
    "10% Off Through Nov 30",
    "20% Off Wind Diffusers",
    "Z06 Cover Is 10% Off",
    "C8 Shirts Are 20% Off",
    "992.1 Fins Are 10% Off",
]
INTERESTS = [
    {"id": "6003176678152", "name": "Automobiles"},
    {"id": "6003146718552", "name": "Auto racing"},
    {"id": "6003346592981", "name": "Online shopping"},
    {"id": "6007828099136", "name": "Luxury goods"},
    {"id": "6003054884732", "name": "Coupons"},
]
BEHAVIORS = [{"id": "6071631541183", "name": "Engaged Shoppers"}]
CUSTOMS = [
    {"id": "23850677898770319"},
    {"id": "23852436185390319"},
    {"id": "23850677905330319"},
    {"id": "23850677908710319"},
]
ADS = [
    {
        "name": "BFCM Coming Soon",
        "status": "ACTIVE",
        "url": COMING_SOON,
        "files": {
            "vertical": "cs-1920p.png",
            "portrait": "cs-1350.png",
            "square": "cs-1080.png",
            "horizontal": "cs-191.png",
        },
    },
    {
        "name": "BFCM Black Friday 10%",
        "status": "PAUSED",
        "url": SALE_URL,
        "files": {
            "vertical": "bf10-916.png",
            "portrait": "bf10-1350.png",
            "square": "bf10-1080.png",
            "horizontal": "bf10-1920-191.png",
        },
    },
    {
        "name": "BFCM Black Friday 20%",
        "status": "PAUSED",
        "url": SALE_URL,
        "files": {
            "vertical": "bf20-916.png",
            "portrait": "bf20-1350.png",
            "square": "bf20-1080.png",
            "horizontal": "bf20-1920-191.png",
        },
    },
    {
        "name": "BFCM Cyber Monday",
        "status": "PAUSED",
        "url": SALE_URL,
        "files": {
            "vertical": "cm-916.png",
            "portrait": "cm-1350.png",
            "square": "cm-1080.png",
            "horizontal": "cm-1920-191.png",
        },
    },
]


def post(token: str, path: str, payload: dict) -> dict:
    time.sleep(1.2)
    res = requests.post(
        f"{GRAPH}/{path}",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=90,
    )
    body = res.json()
    if "error" in body:
        print(json.dumps(body["error"], indent=2))
        raise SystemExit(1)
    return body


def upload(token: str, path: Path) -> str:
    time.sleep(1.2)
    with path.open("rb") as handle:
        res = requests.post(
            f"{GRAPH}/act_{ACT}/adimages",
            data={"access_token": token},
            files={"filename": (path.name, handle, "image/png")},
            timeout=90,
        )
    body = res.json()
    if "error" in body:
        print(json.dumps(body["error"], indent=2))
        raise SystemExit(1)
    return list(body["images"].values())[0]["hash"]


def labeled(texts: list[str], labels: list[str]) -> list[dict]:
    return [{"text": text, "adlabels": [{"name": label} for label in labels]} for text in texts]


def creative(token: str, ad: dict, hashes: dict[str, str]) -> str:
    labels = {
        "vertical": "img_vertical",
        "portrait": "img_portrait",
        "horizontal": "img_horizontal",
        "square": "img_square",
        "body_vertical": "body_vertical",
        "body_portrait": "body_portrait",
        "body_horizontal": "body_horizontal",
        "body_square": "body_square",
        "title_vertical": "title_vertical",
        "title_portrait": "title_portrait",
        "title_horizontal": "title_horizontal",
        "title_square": "title_square",
        "desc_vertical": "desc_vertical",
        "desc_portrait": "desc_portrait",
        "desc_horizontal": "desc_horizontal",
        "desc_square": "desc_square",
        "link_vertical": "link_vertical",
        "link_portrait": "link_portrait",
        "link_horizontal": "link_horizontal",
        "link_square": "link_square",
    }
    body_labels = [labels[key] for key in ("body_vertical", "body_portrait", "body_horizontal", "body_square")]
    title_labels = [labels[key] for key in ("title_vertical", "title_portrait", "title_horizontal", "title_square")]
    desc_labels = [labels[key] for key in ("desc_vertical", "desc_portrait", "desc_horizontal", "desc_square")]
    link_labels = [labels[key] for key in ("link_vertical", "link_portrait", "link_horizontal", "link_square")]

    def rule(priority: int, image: str, slot: str, spec: dict) -> dict:
        return {
            "priority": priority,
            "image_label": {"name": labels[image]},
            "body_label": {"name": labels[f"body_{slot}"]},
            "title_label": {"name": labels[f"title_{slot}"]},
            "description_label": {"name": labels[f"desc_{slot}"]},
            "link_url_label": {"name": labels[f"link_{slot}"]},
            "customization_spec": spec,
        }

    payload = {
        "name": ad["name"],
        "object_story_spec": {"page_id": PAGE_ID, "instagram_user_id": IG_USER_ID},
        "asset_feed_spec": {
            "optimization_type": "PLACEMENT",
            "images": [{"hash": hashes[slot], "adlabels": [{"name": labels[slot]}]} for slot in ("vertical", "portrait", "horizontal", "square")],
            "bodies": labeled(PRIMARY, body_labels),
            "titles": labeled(HEADLINES, title_labels),
            "descriptions": labeled(DESCRIPTIONS[:1], desc_labels),
            "link_urls": [{"website_url": ad["url"], "adlabels": [{"name": label} for label in link_labels]}],
            "call_to_action_types": ["SHOP_NOW"],
            "ad_formats": ["SINGLE_IMAGE"],
            "asset_customization_rules": [
                rule(1, "vertical", "vertical", {
                    "publisher_platforms": ["facebook", "instagram", "messenger"],
                    "facebook_positions": ["story", "facebook_reels"],
                    "instagram_positions": ["story", "reels"],
                    "messenger_positions": ["story"],
                }),
                rule(2, "horizontal", "horizontal", {
                    "publisher_platforms": ["facebook"],
                    "facebook_positions": ["right_hand_column", "search"],
                }),
                rule(3, "portrait", "portrait", {
                    "publisher_platforms": ["facebook", "instagram"],
                    "facebook_positions": ["feed", "marketplace", "profile_feed"],
                    "instagram_positions": ["stream", "explore", "profile_feed"],
                }),
                rule(4, "square", "square", {}),
            ],
        },
    }
    return post(token, f"act_{ACT}/adcreatives", payload)["id"]


def main() -> None:
    token = load_token()
    existing = requests.get(
        f"{GRAPH}/act_{ACT}/campaigns",
        headers={"Authorization": f"Bearer {token}"},
        params={"fields": "id,name,status", "limit": 100},
        timeout=60,
    ).json()
    camp = None
    for row in existing.get("data") or []:
        if row.get("name") == "AS | RGS | Purchase | BFCM":
            camp = row
            print(f"Reusing campaign {row['id']} {row.get('status')}")
            break
    if camp is None:
        camp = post(
            token,
            f"act_{ACT}/campaigns",
            {
                "name": "AS | RGS | Purchase | BFCM",
                "objective": "OUTCOME_SALES",
                "status": "PAUSED",
                "special_ad_categories": [],
                "daily_budget": 2500,
                "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
            },
        )
        print(f"Campaign {camp['id']} PAUSED")
    adsets = requests.get(
        f"{GRAPH}/{camp['id']}/adsets",
        headers={"Authorization": f"Bearer {token}"},
        params={"fields": "id,name", "limit": 20},
        timeout=60,
    ).json()
    adset = None
    for row in adsets.get("data") or []:
        if row.get("name") == "BFCM Sale Shoppers":
            adset = row
            print(f"Reusing ad set {row['id']}")
            break
    if adset is None:
        adset = post(
            token,
            f"act_{ACT}/adsets",
            {
                "campaign_id": camp["id"],
                "name": "BFCM Sale Shoppers",
                "status": "ACTIVE",
                "billing_event": "IMPRESSIONS",
                "optimization_goal": "OFFSITE_CONVERSIONS",
                "destination_type": "WEBSITE",
                "promoted_object": {"pixel_id": PIXEL_ID, "custom_event_type": "PURCHASE"},
                "targeting": {
                    "geo_locations": {"countries": ["US"]},
                    "age_min": 25,
                    "age_max": 65,
                    "flexible_spec": [{
                        "interests": INTERESTS,
                        "behaviors": BEHAVIORS,
                        "custom_audiences": CUSTOMS,
                    }],
                    "targeting_automation": {"advantage_audience": 0},
                },
            },
        )
        print(f"Ad set {adset['id']} ACTIVE")
    receipt = {"campaign_id": camp["id"], "adset_id": adset["id"], "pixel_id": PIXEL_ID, "ads": []}
    for ad in ADS:
        hashes = {slot: upload(token, ROOT / filename) for slot, filename in ad["files"].items()}
        creative_id = creative(token, ad, hashes)
        created = post(
            token,
            f"act_{ACT}/ads",
            {
                "name": ad["name"],
                "adset_id": adset["id"],
                "creative": {"creative_id": creative_id},
                "status": ad["status"],
            },
        )
        print(f"Ad {created['id']} {ad['name']} {ad['status']}")
        receipt["ads"].append({"id": created["id"], "name": ad["name"], "status": ad["status"], "creative_id": creative_id, "url": ad["url"]})
    out = Path("launches/radiator-grille-store-bfcm/meta_result.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
