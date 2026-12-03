#!/usr/bin/env python3
"""Add one placement-mapped video ad per BFCM creative on the live Meta ad set."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from execute_rgs_bfcm_meta import (
    ACT,
    DESCRIPTIONS,
    GRAPH,
    HEADLINES,
    IG_USER_ID,
    PAGE_ID,
    PRIMARY,
    SALE_URL,
    COMING_SOON,
    labeled,
    post,
)
from meta_api import load_token

ROOT = Path("/tmp/rgs-bfcm/video")
ADSET_ID = "120250418211230320"
ADS = [
    {
        "name": "BFCM Coming Soon — Video",
        "status": "ACTIVE",
        "url": COMING_SOON,
        "files": {
            "vertical": "cs-916.mp4",
            "portrait": "cs-45.mp4",
            "square": "cs-11.mp4",
            "horizontal": "cs-169.mp4",
        },
    },
    {
        "name": "BFCM Black Friday 10% — Video",
        "status": "PAUSED",
        "url": SALE_URL,
        "files": {
            "vertical": "bf10-916.mov",
            "portrait": "bf10-45.mp4",
            "square": "bf10-11.mp4",
            "horizontal": "bf10-169.mp4",
        },
    },
    {
        "name": "BFCM Black Friday 20% — Video",
        "status": "PAUSED",
        "url": SALE_URL,
        "files": {
            "vertical": "bf20-916.mov",
            "portrait": "bf20-45.mp4",
            "square": "bf20-11.mp4",
            "horizontal": "bf20-169.mp4",
        },
    },
    {
        "name": "BFCM Cyber Monday — Video",
        "status": "PAUSED",
        "url": SALE_URL,
        "files": {
            "vertical": "cm-916.mp4",
            "portrait": "cm-45.mp4",
            "square": "cm-11.mp4",
            "horizontal": "cm-169.mp4",
        },
    },
]


def upload_video(token: str, path: Path) -> str:
    with path.open("rb") as handle:
        res = requests.post(
            f"{GRAPH}/act_{ACT}/advideos",
            data={"access_token": token, "title": path.stem},
            files={"source": (path.name, handle, "application/octet-stream")},
            timeout=180,
        )
    body = res.json()
    if "error" in body or "id" not in body:
        raise SystemExit(f"Video upload failed {path.name}: {body}")
    print(f"Uploaded {path.name} {body['id']}")
    return body["id"]


def thumbnail(token: str, video_id: str) -> str:
    for _ in range(40):
        res = requests.get(
            f"{GRAPH}/{video_id}",
            headers={"Authorization": f"Bearer {token}"},
            params={"fields": "status,picture"},
            timeout=60,
        ).json()
        status = ((res.get("status") or {}).get("video_status")) or ""
        picture = res.get("picture") or ""
        if picture and status in ("ready", "processing"):
            if status == "ready" or picture:
                if status == "ready":
                    return picture
        if status == "error":
            raise SystemExit(f"Video {video_id} failed processing: {res}")
        time.sleep(8)
    raise SystemExit(f"Video {video_id} thumbnail not ready")


def creative(token: str, ad: dict, videos: dict[str, tuple[str, str]]) -> str:
    labels = {slot: f"vid_{slot}" for slot in ("vertical", "portrait", "horizontal", "square")}
    body_labels = [f"body_{slot}" for slot in labels]
    title_labels = [f"title_{slot}" for slot in labels]
    desc_labels = [f"desc_{slot}" for slot in labels]
    link_labels = [f"link_{slot}" for slot in labels]

    def rule(priority: int, slot: str, spec: dict) -> dict:
        return {
            "priority": priority,
            "video_label": {"name": labels[slot]},
            "body_label": {"name": f"body_{slot}"},
            "title_label": {"name": f"title_{slot}"},
            "description_label": {"name": f"desc_{slot}"},
            "link_url_label": {"name": f"link_{slot}"},
            "customization_spec": spec,
        }

    payload = {
        "name": ad["name"],
        "object_story_spec": {"page_id": PAGE_ID, "instagram_user_id": IG_USER_ID},
        "asset_feed_spec": {
            "optimization_type": "PLACEMENT",
            "videos": [
                {
                    "video_id": videos[slot][0],
                    "thumbnail_url": videos[slot][1],
                    "adlabels": [{"name": labels[slot]}],
                }
                for slot in labels
            ],
            "bodies": labeled(PRIMARY, body_labels),
            "titles": labeled(HEADLINES, title_labels),
            "descriptions": labeled(DESCRIPTIONS[:1], desc_labels),
            "link_urls": [{"website_url": ad["url"], "adlabels": [{"name": label} for label in link_labels]}],
            "call_to_action_types": ["SHOP_NOW"],
            "ad_formats": ["SINGLE_VIDEO"],
            "asset_customization_rules": [
                rule(1, "vertical", {
                    "publisher_platforms": ["facebook", "instagram", "messenger"],
                    "facebook_positions": ["story", "facebook_reels"],
                    "instagram_positions": ["story", "reels"],
                    "messenger_positions": ["story"],
                }),
                rule(2, "horizontal", {
                    "publisher_platforms": ["facebook"],
                    "facebook_positions": ["instream_video", "video_feeds"],
                }),
                rule(3, "portrait", {
                    "publisher_platforms": ["facebook", "instagram"],
                    "facebook_positions": ["feed"],
                    "instagram_positions": ["stream", "explore"],
                }),
                rule(4, "square", {}),
            ],
        },
    }
    return post(token, f"act_{ACT}/adcreatives", payload)["id"]


def main() -> None:
    token = load_token()
    existing = requests.get(
        f"{GRAPH}/{ADSET_ID}/ads",
        headers={"Authorization": f"Bearer {token}"},
        params={"fields": "name", "limit": 50},
        timeout=60,
    ).json()
    have = {row.get("name") for row in existing.get("data") or []}
    for ad in ADS:
        if ad["name"] in have:
            print(f"Already exists {ad['name']}")
            continue
        uploaded = {}
        for slot, filename in ad["files"].items():
            video_id = upload_video(token, ROOT / filename)
            uploaded[slot] = (video_id, None)
        ready = {slot: (video_id, thumbnail(token, video_id)) for slot, (video_id, _) in uploaded.items()}
        creative_id = creative(token, ad, ready)
        created = post(
            token,
            f"act_{ACT}/ads",
            {
                "name": ad["name"],
                "adset_id": ADSET_ID,
                "creative": {"creative_id": creative_id},
                "status": ad["status"],
            },
        )
        print(f"Ad {created['id']} {ad['name']} {ad['status']}")


if __name__ == "__main__":
    main()
