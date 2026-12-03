#!/usr/bin/env python3
"""
Rebuild Jenkinson's Boardwalk Meta Campaign according to the 2026-27 Off-Season Strategy PDF.

Architecture:
- Campaign: Open All Year | 2026-27 (Traffic, Landing Page Views, PAUSED)
- 4 Ad Sets (Audiences) with PDF percentage budget splits ($1,500/mo -> $49.32/day):
  1. Core Local Families (40% -> $19.73/day) | Ages 25-54, Female, Local 15-20mi, Family/Parenting interests
  2. First-Party Data (25% -> $12.33/day) | Local 20mi, Mailchimp & Customer lists
  3. Digital Retargeting (20% -> $9.86/day) | Local 20mi, Website visitors & FB/IG engagers
  4. Emerging Markets (15% -> $7.40/day) | Northern Monmouth, Middlesex & Mercer Counties
- 6 Ads per Ad Set (DEGREES_OF_FREEDOM / Multiple Text Options on Primary Text, Headline, Description):
  1. Open All Year — Static (Static graphic + all 3 primary texts, headlines, descriptions)
  2. Open All Year — Video (Video cut + all 3 primary texts, headlines, descriptions)
  3. Arcade Happy Hour — Static (Static graphic + all 3 primary texts, headlines, descriptions)
  4. Arcade Happy Hour — Video (Video cut + all 3 primary texts, headlines, descriptions)
  5. Birthday Parties — Static (Static graphic + all 3 primary texts, headlines, descriptions)
  6. Birthday Parties — Video (Video cut + all 3 primary texts, headlines, descriptions)
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gads_client import RUNS
from meta_api import act_digits, graph, load_token

ACT = act_digits("act_265752591")
PAGE_ID = "137970006215171"
IG_ID = "17841401159833017"
CAMP_ID = "52621392307314"

# Geo coordinates: Point Pleasant Beach NJ (40.0912, -74.0479)
LOC_PPB_20MI = [{"latitude": 40.0912, "longitude": -74.0479, "radius": 20.0, "distance_unit": "mile"}]
LOC_PPB_15MI = [{"latitude": 40.0912, "longitude": -74.0479, "radius": 15.0, "distance_unit": "mile"}]
# Emerging markets: Northern Monmouth / Middlesex / Mercer (approx center lat 40.35, lon -74.35, radius 25mi)
LOC_EMERGING = [{"latitude": 40.3500, "longitude": -74.3500, "radius": 25.0, "distance_unit": "mile"}]

# Targeting interests
INTERESTS_FAMILY = [
    {"id": "6003476182657", "name": "Family"},
    {"id": "6003232518610", "name": "Parenting"},
    {"id": "6002991239659", "name": "Motherhood"},
    {"id": "6003301879911", "name": "Family entertainment center"},
]

# Custom audiences
AUDIENCES_FIRST_PARTY = [
    {"id": "52583823678514", "name": "Jenkinson's Boardwalk Mailchimp Subscribers"},
    {"id": "6979141537510", "name": "Mailchimp - Engaged Subscribers as of 2.17.csv"},
    {"id": "52583823838514", "name": "Easter Sale Customers 2026"},
    {"id": "6755276250710", "name": "2024 Emails and ZIPs List"},
]

AUDIENCES_RETARGETING = [
    {"id": "52583240417514", "name": "Website Visitors to Jenkinsons.com"},
    {"id": "6293798973310", "name": "People who currently like or follow your Page: Jenkinson's Boardwalk"},
    {"id": "52583240459114", "name": "Jenkinsons Facebook Followers"},
    {"id": "52583240504114", "name": "Jenkinson's Instagram Audience"},
    {"id": "52601437990714", "name": "Event Engagers | 365d"},
    {"id": "6932519500310", "name": "Seas and Greetings Website Page"},
    {"id": "6903754418910", "name": "Visitors of Boo at the Boardwalk Page"},
]


def load_assets() -> tuple[dict, dict]:
    vids_path = Path("launches/jenkinsons-open-all-year/video_ids.json")
    vids = json.loads(vids_path.read_text()) if vids_path.exists() else {}

    hashes = {
        "oay": "6887af15c86337b46300b3a3a65ead3f",   # oay-general-4x5
        "hp": "215a5a0a29dcc49251ab9bdce0c73f74",     # hp-both-ig
        "bday": "09ba95b11b89a9bb85e1771ba2c4c2c7",   # bday-arcade-4x5
    }
    return hashes, vids


def create_creatives(token: str) -> dict[str, str]:
    hashes, vids = load_assets()

    # Creative 1: Open All Year — Static (with multiple text options)
    c_oay_static = {
        "name": "Open All Year — Static (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "link_data": {
                "link": "https://jenkinsons.com/enjoy-all-year/",
                "caption": "jenkinsons.com",
                "image_hash": hashes["oay"],
                "attachment_style": "link",
                "call_to_action": {"type": "LEARN_MORE"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [
                {
                    "text": (
                        "🎉 The fun never stops at Jenkinson's Boardwalk!\n"
                        "Enjoy family fun ALL YEAR LONG at the Jersey Shore! From exciting games at our arcades and amazing marine life at Jenkinson's Aquarium to delicious treats from the Sweet Shop, there's always something fun to do!\n"
                        "Whether it's an after-school adventure or a weekend family outing, make more memories at Jenkinson's Boardwalk!\n"
                        "Open daily, all year round!"
                    )
                },
                {
                    "text": (
                        "🌊 Your favorite Jersey Shore destination is open ALL YEAR LONG!\n"
                        "Who says boardwalk fun is just for summer? Visit Jenkinson's Aquarium, Jenkinson's South & Pavilion Arcades, and the Sweet Shop for year-round family fun!\n"
                        "Explore underwater wonders, challenge your family to exciting arcade games, and enjoy your favorite sweet treats.\n"
                        "There's always a reason to visit Jenkinson's Boardwalk!"
                    )
                },
                {
                    "text": (
                        "🎮 Looking for something fun to do with the family?\n"
                        "Jenkinson's Boardwalk has you covered all year long! Enjoy HALF PRICE arcade games daily, discover incredible marine life at Jenkinson's Aquarium, and stop by the Sweet Shop for a delicious treat!\n"
                        "Perfect for after-school fun, weekends, and family adventures at the Jersey Shore.\n"
                        "The fun never stops at Jenkinson's Boardwalk!"
                    )
                },
            ],
            "titles": [
                {"text": "Enjoy Jenkinson's ALL YEAR LONG!"},
                {"text": "The Fun Never Stops at Jenkinson's!"},
                {"text": "Year-Round Family Fun at the Jersey Shore!"},
            ],
            "descriptions": [
                {"text": "Aquarium, Arcades & Sweet Shop Open Daily!"},
                {"text": "Your Favorite Boardwalk Fun, All Year Long!"},
                {"text": "Half Price Arcade Games Daily & So Much More!"},
            ],
        },
    }

    # Creative 2: Open All Year — Video (with multiple text options)
    c_oay_video = {
        "name": "Open All Year — Video (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "video_data": {
                "video_id": vids.get("oay-1080x1350.mp4") or "3004940543198827",
                "image_hash": hashes["oay"],
                "call_to_action": {
                    "type": "LEARN_MORE",
                    "value": {
                        "link": "https://jenkinsons.com/enjoy-all-year/",
                        "link_caption": "jenkinsons.com",
                    },
                },
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": c_oay_static["asset_feed_spec"]["bodies"],
            "titles": c_oay_static["asset_feed_spec"]["titles"],
            "descriptions": c_oay_static["asset_feed_spec"]["descriptions"],
        },
    }

    # Creative 3: Half Price Arcade — Static (with multiple text options)
    c_hp_static = {
        "name": "Half Price Arcade Games — Static (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "link_data": {
                "link": "https://jenkinsons.com/enjoy-all-year/",
                "caption": "jenkinsons.com",
                "image_hash": hashes["hp"],
                "attachment_style": "link",
                "call_to_action": {"type": "LEARN_MORE"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [
                {
                    "text": (
                        "🕹️ Half Price Games. Double the Fun!\n"
                        "Enjoy HALF PRICE arcade games DAILY at Jenkinson's Boardwalk! Visit the Pavilion Arcade from 3–5 PM or Jenkinson's South Arcade from 3–7 PM for more games, more prizes, and more family fun!\n"
                        "The arcade fun never stops at Jenkinson's Boardwalk!"
                    )
                },
                {
                    "text": (
                        "🎉 Your favorite arcade games are HALF PRICE every day!\n"
                        "Keep the family fun going all year long at Jenkinson's Boardwalk! From classic arcade favorites to exciting new games, there's something for everyone to enjoy.\n"
                        "Pavilion Arcade: 3–5 PM Daily\nSouth Arcade: 3–7 PM Daily\n"
                        "Make your next family outing twice as fun for half the price!"
                    )
                },
                {
                    "text": (
                        "🕹️ Looking for after school fun on the Jersey Shore?\n"
                        "Head to Jenkinson's Boardwalk for HALF PRICE arcade games every single day!\n"
                        "Enjoy your favorite games at the Pavilion Arcade from 3–5 PM and Jenkinson's South Arcade from 3–7 PM.\n"
                        "Perfect for after-school adventures, weekend outings, and year-round family fun!"
                    )
                },
            ],
            "titles": [
                {"text": "Half Price Arcade Games DAILY!"},
                {"text": "Double the Fun. Half the Price!"},
                {"text": "Arcade Fun All Year Long!"},
            ],
            "descriptions": [
                {"text": "Half Price Games Every Day at Jenkinson's!"},
                {"text": "More Games. More Fun. Half the Price!"},
            ],
        },
    }

    # Creative 4: Half Price Arcade — Video (with multiple text options)
    c_hp_video = {
        "name": "Half Price Arcade Games — Video (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "video_data": {
                "video_id": vids.get("hp-1080x1350.mp4") or "1143366765118931",
                "image_hash": hashes["hp"],
                "call_to_action": {
                    "type": "LEARN_MORE",
                    "value": {
                        "link": "https://jenkinsons.com/enjoy-all-year/",
                        "link_caption": "jenkinsons.com",
                    },
                },
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": c_hp_static["asset_feed_spec"]["bodies"],
            "titles": c_hp_static["asset_feed_spec"]["titles"],
            "descriptions": c_hp_static["asset_feed_spec"]["descriptions"],
        },
    }

    # Creative 5: Birthday Parties — Static (with multiple text options)
    c_bday_static = {
        "name": "Arcade Birthday Parties — Static (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "link_data": {
                "link": (
                    "https://us.partywirks.com/storefront_express/main/vendor/"
                    "jenkinsonssouth/637?package=3103"
                ),
                "caption": "partywirks.com",
                "image_hash": hashes["bday"],
                "attachment_style": "link",
                "call_to_action": {"type": "BOOK_TRAVEL"},
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": [
                {
                    "text": (
                        "🎉 Level up their next birthday at Jenkinson’s South Arcade!\n"
                        "Celebrate with exciting arcade games, awesome prizes, and your very own private party room! Plus, when you book a birthday party, the birthday child celebrates for FREE!\n"
                        "Make their next birthday unforgettable. Book your party today!"
                    )
                },
                {
                    "text": (
                        "🎂 Planning your child's next birthday party? We've got the fun covered!\n"
                        "Host an unforgettable celebration at Jenkinson’s South Arcade with a private party room, exciting arcade games, and plenty of fun for everyone!\n"
                        "Best of all, the birthday child celebrates for FREE!\n"
                        "Make their special day one to remember. Book your party today!"
                    )
                },
                {
                    "text": (
                        "🕹️ BIG GAMES. BIG FUN. BIG BIRTHDAY MEMORIES!\n"
                        "Celebrate at Jenkinson’s South Arcade with exciting games, a private party room, and nonstop birthday fun!\n"
                        "Plus, the birthday child celebrates for FREE!\n"
                        "Book your arcade birthday party today!"
                    )
                },
            ],
            "titles": [
                {"text": "Level Up Their Next Birthday!"},
                {"text": "Birthday Parties Made FUN!"},
                {"text": "Arcade Birthday Parties at Jenkinson's!"},
            ],
            "descriptions": [
                {"text": "Private party room available. Birthday child celebrates FREE!"},
                {"text": "Arcade games, private party room & birthday fun!"},
                {"text": "Birthday Child Celebrates FREE!"},
            ],
        },
    }

    # Creative 6: Birthday Parties — Video (with multiple text options)
    c_bday_video = {
        "name": "Arcade Birthday Parties — Video (Multi-Text)",
        "object_story_spec": {
            "page_id": PAGE_ID,
            "instagram_user_id": IG_ID,
            "video_data": {
                "video_id": vids.get("bday-1080x1350.mp4") or "1525033629521356",
                "image_hash": hashes["bday"],
                "call_to_action": {
                    "type": "BOOK_TRAVEL",
                    "value": {
                        "link": (
                            "https://us.partywirks.com/storefront_express/main/vendor/"
                            "jenkinsonssouth/637?package=3103"
                        ),
                        "link_caption": "partywirks.com",
                    },
                },
            },
        },
        "asset_feed_spec": {
            "optimization_type": "DEGREES_OF_FREEDOM",
            "bodies": c_bday_static["asset_feed_spec"]["bodies"],
            "titles": c_bday_static["asset_feed_spec"]["titles"],
            "descriptions": c_bday_static["asset_feed_spec"]["descriptions"],
        },
    }

    creatives = {}
    specs = [
        ("oay_static", c_oay_static),
        ("oay_video", c_oay_video),
        ("hp_static", c_hp_static),
        ("hp_video", c_hp_video),
        ("bday_static", c_bday_static),
        ("bday_video", c_bday_video),
    ]
    for key, spec in specs:
        res = graph("POST", f"act_{ACT}/adcreatives", token, spec)
        creatives[key] = res["id"]
        print(f"Created creative '{spec['name']}' -> ID: {res['id']}")

    return creatives


def main() -> None:
    token = load_token()

    print(f"=== REBUILDING JENKINSON'S META CAMPAIGN {CAMP_ID} TO PDF SPEC ===")

    # 1. Clean up existing ad sets in CAMP_ID
    print("\n1. Cleaning up existing ad sets...")
    existing = graph("GET", f"{CAMP_ID}/adsets?fields=id,name", token).get("data", [])
    for as_item in existing:
        graph("DELETE", as_item["id"], token)
        print(f" - Deleted previous ad set {as_item['id']} ('{as_item.get('name')}')")

    # 2. Build the 6 Master Creatives with DEGREES_OF_FREEDOM multiple text options
    print("\n2. Building 6 Master Creatives (Multiple Text Options + Video)...")
    creatives = create_creatives(token)

    # 3. Create the 4 Ad Sets from Section 2 of PDF
    print("\n3. Creating 4 Ad Sets matching PDF Architecture...")
    adset_specs = [
        {
            "name": "1. Core Local Families (40%)",
            "daily_budget": 1973,  # $19.73/day
            "targeting": {
                "geo_locations": {"custom_locations": LOC_PPB_15MI},
                "age_min": 25,
                "age_max": 54,
                "genders": [2],  # Female / Women
                "flexible_spec": [{"interests": [{"id": i["id"]} for i in INTERESTS_FAMILY]}],
                "targeting_automation": {"advantage_audience": 0},
            },
        },
        {
            "name": "2. First-Party Data (25%)",
            "daily_budget": 1233,  # $12.33/day
            "targeting": {
                "geo_locations": {"custom_locations": LOC_PPB_20MI},
                "custom_audiences": [{"id": a["id"]} for a in AUDIENCES_FIRST_PARTY],
                "targeting_automation": {"advantage_audience": 0},
            },
        },
        {
            "name": "3. Digital Retargeting (20%)",
            "daily_budget": 986,  # $9.86/day
            "targeting": {
                "geo_locations": {"custom_locations": LOC_PPB_20MI},
                "custom_audiences": [{"id": a["id"]} for a in AUDIENCES_RETARGETING],
                "targeting_automation": {"advantage_audience": 0},
            },
        },
        {
            "name": "4. Emerging Markets (15%)",
            "daily_budget": 740,  # $7.40/day
            "targeting": {
                "geo_locations": {"custom_locations": LOC_EMERGING},
                "age_min": 25,
                "age_max": 54,
                "flexible_spec": [{"interests": [{"id": i["id"]} for i in INTERESTS_FAMILY]}],
                "targeting_automation": {"advantage_audience": 0},
            },
        },
    ]

    created_adsets = []
    ad_manifest = [
        ("Open All Year — Static", creatives["oay_static"]),
        ("Open All Year — Video", creatives["oay_video"]),
        ("Arcade Happy Hour — Static", creatives["hp_static"]),
        ("Arcade Happy Hour — Video", creatives["hp_video"]),
        ("Arcade Birthday Parties — Static", creatives["bday_static"]),
        ("Arcade Birthday Parties — Video", creatives["bday_video"]),
    ]

    total_ads_created = 0
    for as_spec in adset_specs:
        as_payload = {
            "name": as_spec["name"],
            "campaign_id": CAMP_ID,
            "status": "PAUSED",
            "billing_event": "IMPRESSIONS",
            "optimization_goal": "LANDING_PAGE_VIEWS",
            "destination_type": "WEBSITE",
            "daily_budget": as_spec["daily_budget"],
            "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
            "targeting": as_spec["targeting"],
        }
        as_res = graph("POST", f"act_{ACT}/adsets", token, as_payload)
        as_id = as_res["id"]
        created_adsets.append({"id": as_id, "name": as_spec["name"]})
        print(f"\nCreated Ad Set: '{as_spec['name']}' -> ID: {as_id}")

        # Create all 6 ads inside this ad set
        for ad_title, creative_id in ad_manifest:
            ad_payload = {
                "name": ad_title,
                "adset_id": as_id,
                "creative": {"creative_id": creative_id},
                "status": "PAUSED",
            }
            ad_res = graph("POST", f"act_{ACT}/ads", token, ad_payload)
            total_ads_created += 1
            print(f"  - Ad '{ad_title}' -> ID: {ad_res['id']}")

    print(
        f"\nSUCCESS! Rebuilt campaign {CAMP_ID}: "
        f"{len(created_adsets)} ad sets, {total_ads_created} ads created (all PAUSED)."
    )

    receipt = {
        "date": date.today().isoformat(),
        "campaign_id": CAMP_ID,
        "ad_account_id": ACT,
        "adsets": created_adsets,
        "creatives": creatives,
        "total_ads": total_ads_created,
    }
    Path("launches/jenkinsons-open-all-year/pdf_rebuild_result.json").write_text(
        json.dumps(receipt, indent=2) + "\n"
    )
    log_path = RUNS / f"{date.today().isoformat()}-jenkinsons-pdf-architecture-rebuild.md"
    log_path.write_text(
        f"# {date.today().isoformat()} Jenkinson's PDF Architecture Rebuild\n\n"
        f"```json\n{json.dumps(receipt, indent=2)}\n```\n"
    )


if __name__ == "__main__":
    main()
