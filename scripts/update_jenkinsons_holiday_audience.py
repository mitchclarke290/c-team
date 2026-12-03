#!/usr/bin/env python3
"""Add Holiday Sale prospecting segments into audience 366168590.

Mitchell 2026-11-24: put the prospecting segments inside
JBW | Holiday Sale | Combined. Segments in one audience_segments
dimension are OR. Income and gender are their own dimensions, so
they apply across the whole audience, including the two user lists.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from google.ads.googleads.errors import GoogleAdsException
from google.protobuf.json_format import MessageToDict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS, build_client, gaql

LOGIN_MCC = "5671434588"
CID = "6650239393"
AUDIENCE_ID = "366168590"
AUDIENCE_RN = f"customers/{CID}/audiences/{AUDIENCE_ID}"
USER_LISTS = (
    f"customers/{CID}/userLists/8108552874",
    f"customers/{CID}/userLists/9511420665",
)
TARGETING = (
    Path.home()
    / ".openclaw/workspaces/b-team/clients/jenkinsons/briefs/holiday-sale/targeting.json"
)
SEARCH_NAME = "JBW | Holiday Sale | Prospecting Search"
BROWSE_NAME = "JBW | Holiday Sale | Prospecting Browsing"
# Closest live catalog rows. There is no Value Seekers row, no Holiday Items
# row, and no gendered Outerwear child under Men's or Women's Apparel.
INTERESTS = (
    ("91000", "Family-Focused", "exact"),
    ("91504", "Beachbound Travelers", "exact"),
    ("91502", "Family Vacationers", "exact"),
    ("93008", "Frequently Attends Live Events", "exact"),
    ("92503", "Bargain Hunters", "exact"),
    ("92502", "Value Shoppers", "brief said Value Seekers"),
    ("92300", "Foodies", "exact"),
    ("80503", "Holiday Items & Decorations", "brief said Holiday Items"),
    ("80508", "Gift Baskets", "exact"),
    ("80311", "Toys", "in-market"),
    ("80866", "Vacation Packages", "exact"),
    ("80442", "Women's Apparel", "no Women's Outerwear child"),
    ("80436", "Men's Apparel", "no Men's Outerwear child"),
    ("80438", "Outerwear", "single in-market outerwear row"),
)
INCOME = (
    "INCOME_RANGE_90_UP",
    "INCOME_RANGE_80_90",
    "INCOME_RANGE_70_80",
    "INCOME_RANGE_60_70",
    "INCOME_RANGE_50_60",
)


def prospecting() -> dict:
    data = json.loads(TARGETING.read_text())
    audiences = data["google"]["audiences"]
    for aud in audiences:
        if aud["name"] == "JBW | Holiday Sale | Prospecting":
            return aud
    sys.exit("Prospecting audience missing from targeting.json")


def existing_custom(client, name: str) -> str | None:
    safe = name.replace("'", "\\'")
    rows = gaql(
        client,
        CID,
        "SELECT custom_audience.resource_name, custom_audience.name "
        "FROM custom_audience "
        f"WHERE custom_audience.name = '{safe}'",
    )
    return rows[0].custom_audience.resource_name if rows else None


def members(client, kind: str, values: list[str]):
    enum = client.enums.CustomAudienceMemberTypeEnum
    out = []
    seen = set()
    for raw in values:
        value = " ".join(raw.split())
        key = value.casefold()
        if not value or key in seen:
            continue
        if kind == "KEYWORD" and len(value) > 80:
            print(f"Skip keyword over 80 chars: {value}")
            continue
        seen.add(key)
        member = client.get_type("CustomAudienceMember")
        member.member_type = getattr(enum, kind)
        if kind == "KEYWORD":
            member.keyword = value
        else:
            member.url = value
        out.append(member)
    return out


def ensure_custom(client, name: str, type_name: str, kind: str, values: list[str]) -> str:
    found = existing_custom(client, name)
    if found:
        print(f"Reusing {found} ({name})")
        return found
    svc = client.get_service("CustomAudienceService")
    op = client.get_type("CustomAudienceOperation")
    aud = op.create
    aud.name = name
    aud.type_ = getattr(client.enums.CustomAudienceTypeEnum, type_name)
    aud.description = "Holiday Sale prospecting seed inside Combined audience 366168590"
    aud.members.extend(members(client, kind, values))
    rn = svc.mutate_custom_audiences(customer_id=CID, operations=[op]).results[0].resource_name
    print(f"Created {rn} ({name}) members={len(aud.members)}")
    return rn


def update_audience(client, search_rn: str, browse_rn: str) -> None:
    svc = client.get_service("AudienceService")
    op = client.get_type("AudienceOperation")
    aud = op.update
    aud.resource_name = AUDIENCE_RN
    aud.description = (
        "Holiday Sale customers, jenkinsons.com users, and prospecting "
        "income, gender, interests, search seeds, and browsing seeds"
    )

    segs = client.get_type("AudienceDimension")
    for rn in USER_LISTS:
        seg = client.get_type("AudienceSegment")
        seg.user_list.user_list = rn
        segs.audience_segments.segments.append(seg)
    for interest_id, _label, _note in INTERESTS:
        seg = client.get_type("AudienceSegment")
        seg.user_interest.user_interest_category = f"customers/{CID}/userInterests/{interest_id}"
        segs.audience_segments.segments.append(seg)
    for rn in (search_rn, browse_rn):
        seg = client.get_type("AudienceSegment")
        seg.custom_audience.custom_audience = rn
        segs.audience_segments.segments.append(seg)
    aud.dimensions.append(segs)

    income = client.get_type("AudienceDimension")
    for name in INCOME:
        income.household_income.income_ranges.append(
            getattr(client.enums.IncomeRangeTypeEnum, name)
        )
    income.household_income.include_undetermined = True
    aud.dimensions.append(income)

    gender = client.get_type("AudienceDimension")
    gender.gender.genders.append(client.enums.GenderTypeEnum.MALE)
    gender.gender.genders.append(client.enums.GenderTypeEnum.FEMALE)
    gender.gender.include_undetermined = True
    aud.dimensions.append(gender)

    op.update_mask.paths.append("description")
    op.update_mask.paths.append("dimensions")
    svc.mutate_audiences(customer_id=CID, operations=[op])
    print(f"Updated {AUDIENCE_RN}")


def dump_audience(client) -> dict:
    rows = gaql(
        client,
        CID,
        "SELECT audience.resource_name, audience.name, audience.description, audience.dimensions "
        "FROM audience "
        f"WHERE audience.id = {AUDIENCE_ID}",
    )
    return MessageToDict(rows[0].audience._pb, preserving_proto_field_name=True)


def main() -> None:
    spec = prospecting()
    client = build_client(LOGIN_MCC)
    try:
        search_rn = ensure_custom(
            client, SEARCH_NAME, "SEARCH", "KEYWORD", spec["search_history_seed"]
        )
        browse_rn = ensure_custom(
            client, BROWSE_NAME, "INTEREST", "URL", spec["browsing_history_seed"]
        )
        update_audience(client, search_rn, browse_rn)
        after = dump_audience(client)
    except GoogleAdsException as ex:
        print("GoogleAdsException")
        for err in ex.failure.errors:
            print(err.message)
            print(err.error_code)
        sys.exit(1)

    receipt = {
        "date": date.today().isoformat(),
        "customer_id": CID,
        "login_mcc": LOGIN_MCC,
        "audience": AUDIENCE_RN,
        "search_custom_audience": search_rn,
        "browsing_custom_audience": browse_rn,
        "interests": [
            {"id": i, "name": n, "note": note} for i, n, note in INTERESTS
        ],
        "income": list(INCOME) + ["include_undetermined"],
        "gender": ["MALE", "FEMALE", "include_undetermined"],
        "kept_user_lists": list(USER_LISTS),
        "combine": (
            "User lists, interests, and custom audiences share one segment "
            "dimension, so they match as OR. Income and gender are separate "
            "dimensions, so they apply to the whole audience."
        ),
        "audience_after": after,
    }
    out = Path("launches/jenkinsons-holiday-sale-pmax/audience_update.json")
    out.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"WROTE {out}")
    run = RUNS / f"{date.today().isoformat()}-jenkinsons-holiday-audience-update.md"
    run.write_text(
        "\n".join(
            [
                "# 2026-11-24 Jenkinson's Holiday Sale audience update",
                "",
                f"- Customer: `{CID}` under MCC `{LOGIN_MCC}`",
                "- Requested by Mitchell Clarke: add Prospecting segments inside Combined.",
                f"- Audience `{AUDIENCE_RN}` updated in place. Name unchanged.",
                f"- Kept user lists `{USER_LISTS[0]}` and `{USER_LISTS[1]}`.",
                f"- Search custom audience: `{search_rn}`",
                f"- Browsing custom audience: `{browse_rn}`",
                "- Income: top 50% plus undetermined. Gender: male, female, undetermined.",
                "- Interests mapped to the live catalog. Value Seekers -> Value Shoppers. Holiday Items -> Holiday Items & Decorations. Women's and Men's Outerwear are not separate rows; Women's Apparel, Men's Apparel, and Outerwear were used.",
                "- Segment dimension is OR. Income and gender apply across the whole audience, including the customer list and the site list.",
                "",
            ]
        )
    )
    print(f"WROTE {run}")


if __name__ == "__main__":
    main()
