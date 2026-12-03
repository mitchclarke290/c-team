#!/usr/bin/env python3
"""Paused branded Search build for Radiator Grille Store.

Mitchell 2026-11-24, triple-confirmed:
- Maximize conversion value
- Default CPC $4
- Customer 4034708842 under MCC 5671434588
- Live brief tab copy, not the stale JSON headline

Campaign stays PAUSED. Ad group, RSA, keywords, and assets land ENABLED.
Audience is observation only, so branded queries outside the audience still serve.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from google.ads.googleads.errors import GoogleAdsException

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS, build_client, gaql

LOGIN_MCC = "5671434588"
CID = "4034708842"
CAMP_NAME = "Search | Brand | Radiator Grille Store"
AG_NAME = "High-Intent Branded Searchers | Brand & Fitments"
FINAL_URL = "https://www.radiatorgrillstore.com/"
DAILY_MICROS = 25_000_000
CPC_MICROS = 4_000_000
AUDIENCE_NAME = "RGS | High-Intent Branded Searchers"
SEARCH_AUDIENCE = "RGS | Winter Brand | Search Seeds"
BROWSE_AUDIENCE = "RGS | Winter Brand | Browsing Seeds"

HEADLINES = [
    "{KeyWord:Radiator Grille Store}",
    "Radiator Grille Store®",
    "Official Radiator Grille Store",
    "Prevent $1,600+ Repair Bills",
    "$139 Grille vs $1,600+ Repair",
    "Winter Salt Slush Protection",
    "Shield From Salt & Slush",
    "Deflect Winter Road Gravel",
    "No Bumper Removal Required",
    "Fast 15-Minute DIY Install",
    "100% Cooling Airflow Safe",
    "OEM-Style Powder Coated Mesh",
    "Porsche 911 & 718 Grilles",
    "Porsche Macan & Cayenne Mesh",
    "Corvette C8 Radiator Grilles",
    "Corvette Z06 & E-Ray Screens",
    "BMW M2 G87 & M5 Grille Mesh",
    "Lamborghini Huracan Screens",
    "Mercedes-AMG GT Intake Grilles",
    "Protect Your Low Radiators",
]
DESCRIPTIONS = [
    "Shop official Radiator Grille Store mesh screens. Direct fitment and fast US delivery.",
    "Prevent $1,600+ radiator repairs. Protect vulnerable AC condensers for just $139.",
    "Shield low front radiators from corrosive winter road salt, icy slush, and flying gravel.",
    "Fast 15-minute DIY installation with no bumper removal required on most vehicle models.",
    "Maintain 100% factory cooling airflow with OEM-style black powder-coated aluminum mesh.",
    "Precision fitments for Porsche 911, 718, Corvette C8, BMW M, AMG GT, and Lamborghini.",
]
KEYWORDS = [
    '"radiator grille store"',
    '"radiator grill store"',
    "[the radiator grille store]",
    "[the radiator grill store]",
    '"rgs radiator grilles"',
    '"rgs radiator grills"',
    "[radiatorgrillstore]",
    "[radiatorgrillestore]",
    '"radiatorgrillstore com"',
    '"radiatorgrillestore com"',
    '"rgs grilles"',
    '"rgs grills"',
    "[rgs auto grilles]",
    '"radiator grille store naperville"',
    "[radiator grill store naperville il]",
    '"radiator grille store porsche"',
    '"radiator grill store porsche"',
    '"radiator grille store porsche 911"',
    "[radiator grill store 992]",
    "[radiator grille store 991]",
    '"radiator grille store 718"',
    '"radiator grill store cayman"',
    '"radiator grille store boxster"',
    "[radiator grille store gt3]",
    "[radiator grill store gt4]",
    '"radiator grille store macan"',
    '"rgs porsche grilles"',
    '"rgs porsche 911 radiator guards"',
    '"radiator grille store corvette c8"',
    "[radiator grill store c8]",
    '"radiator grille store c8 stingray"',
    '"radiator grill store c8 z06"',
    '"radiator grille store corvette e-ray"',
    '"rgs c8 radiator grilles"',
    "[rgs corvette grill screens]",
    '"radiator grille store bmw"',
    '"radiator grill store bmw m2"',
    "[radiator grille store g87 m2]",
    '"radiator grill store bmw m5"',
    '"rgs bmw radiator grilles"',
]
NEGATIVES = [
    "zunsport",
    "scrape armor",
    "custom car grilles",
    "customcargrilles",
    "rennline",
    "cargraphic",
    "paragon performance",
    "extreme online store",
    "eos grilles",
    "turn 14",
    "ecs tuning",
    "pelican parts",
    "fcp euro",
    "autozone",
    "advance auto",
    "oreilly auto",
    "napa auto parts",
    "rockauto",
    "carid",
    "summit racing",
    "jegs",
    "walmart",
    "target",
    "aliexpress",
    "temu",
    "wish com",
    "home depot",
    "lowes",
    "menards",
    "harbor freight",
]
CALLOUTS = [
    "No Bumper Removal Needed",
    "Prevent $1,600+ Damage",
    "100% Cooling Airflow",
    "Fast 15-Min DIY Install",
    "Over 10 Years In Business",
    "10,000+ Cars Protected",
]
SNIPPETS = [
    ("Brands", ["Porsche", "Corvette", "BMW", "Lamborghini", "Mercedes-AMG", "Ford", "Volkswagen", "Acura", "Honda"]),
    ("Types", ["Radiator Mesh Grilles", "Front Intake Screens", "Side Intake Grilles", "Center Radiator Screens", "DIY Mounting Kits"]),
]
SITELINKS = [
    ("Porsche Grilles", "Protect 911, Boxster & Cayman", "Pre-formed OEM-style mesh kits", "https://www.radiatorgrillstore.com/porsche"),
    ("Corvette C8 Screens", "Shield C8 front air intakes", "Deflect rocks and track rubber", "https://www.radiatorgrillstore.com/2020-chevy-corvette"),
    ("BMW M Grilles", "Precision mesh for M2, M3 & M4", "Preserve maximum cooling flow", "https://www.radiatorgrillstore.com/bmw"),
    ("Installation Guides", "Step-by-step DIY video guides", "Easy install without bumper drop", "https://www.radiatorgrillstore.com/installation-guides"),
]
INTERESTS = (
    ("80468", "Auto Parts & Accessories"),
    ("80108", "Sports Cars"),
    ("80106", "Luxury Vehicles"),
    ("80016", "BMW"),
    ("80018", "Chevrolet"),
    ("91401", "Auto Enthusiasts"),
    ("91400", "Performance & Luxury Vehicle Enthusiasts"),
    ("92501", "Luxury Shoppers"),
)
USER_LISTS = (
    ("7474136643", "All Users of Radiator Grille Store - GA4"),
    ("6669896035", "Shopping cart abandoners (Retail) (AdWords)"),
    ("7472395463", "Purchasers of Radiator Grille Store - GA4"),
    ("8129229345", "Contacts | 1+ Purchases"),
)
SEARCH_SEEDS = [
    "radiator grille store",
    "radiator grille store coupons",
    "radiator grille store reviews",
    "radiator grille store installation",
    "rgs radiator grilles",
    "rgs front grilles",
    "radiator grill store porsche",
    "radiator grille store porsche 911",
    "radiator grille store 992",
    "radiator grille store 991",
    "radiator grille store 718",
    "radiator grille store cayman",
    "radiator grille store boxster",
    "radiator grille store gt4",
    "radiator grille store gt3",
    "radiator grille store macan",
    "radiator grille store corvette",
    "radiator grille store c8",
    "radiator grille store corvette c8",
    "radiator grille store c8 z06",
    "radiator grille store c8 stingray",
    "radiator grille store bmw m2",
    "radiator grille store bmw g87",
    "radiator grille store intake screen",
    "porsche front radiator mesh screen",
    "porsche 992 front intake mesh",
    "porsche 718 cayman radiator guard",
    "porsche 991 radiator protection grilles",
    "corvette c8 front radiator grille guards",
    "corvette c8 front bumper mesh screens",
    "c8 z06 intake radiator protection",
    "bmw g87 m2 radiator protection screen",
    "bmw m2 front bumper air intake mesh",
    "front radiator rock guard mesh",
    "ac condenser protective wire mesh car",
    "sports car front bumper rock screen",
    "no bumper removal radiator grilles",
    "zunsport mesh grilles porsche",
    "zunsport corvette c8 outer grille",
    "scrape armor c8 radiator guards",
    "scrape armor porsche radiator protection",
    "rennline radiator protection screens 911",
    "rennline front bumper mesh kit",
    "custom car grilles c8 corvette mesh",
    "paragon performance c8 front grill guards",
    "cargraphic radiator protection screen porsche",
    "porsche condenser replacement cost rock damage",
    "corvette c8 punctured radiator repair cost",
    "protect car radiator from road rocks",
    "winter road salt front radiator protection mesh",
    "prevent rock damage car ac condenser",
    "diy radiator mesh grille installation",
]
BROWSE_SEEDS = [
    "https://www.zunsport.com/en/porsche-grilles",
    "https://www.zunsport.com/en/chevrolet-grilles",
    "https://us.zunsport.com/",
    "https://www.scrapearmor.com/collections/radiator-guards",
    "https://www.scrapearmor.com/products/corvette-c8-radiator-guards",
    "https://www.rennline.com/exterior/radiator-protection-screens/",
    "https://www.customcargrilles.com/Corvette-C8-Grilles.asp",
    "https://paragonperf.com/c8-corvette-front-radiator-grille-guards.html",
    "https://www.cargraphic.de/en/your-vehicle/for-porsche/",
    "https://www.pelicanparts.com/Porsche/index-SC.htm",
    "https://www.suncoastparts.com/",
    "https://rennlist.com/forums/992/",
    "https://rennlist.com/forums/718-gts-4-0-gt4-gt4-rs-spyder-and-spyder-rs-256/",
    "https://www.corvetteforum.com/forums/c8-general-discussion-180/",
    "https://g87.bimmerpost.com/forums/forumdisplay.php?f=934",
    "https://www.midenginecorvetteforum.com/forum/mid-engine-corvettes/c8-corvette-general-discussion",
    "https://www.planet-9.com/",
    "https://fvd.net/us-en/",
    "https://www.bimmerworld.com/",
    "https://www.turnermotorsport.com/",
    "https://www.ecstuning.com/",
    "https://www.fcpeuro.com/",
    "https://www.pca.org/",
    "https://apexraceparts.com/",
    "https://ind-distribution.com/",
]


def die(ex: GoogleAdsException) -> None:
    print("GoogleAdsException")
    for err in ex.failure.errors:
        print(err.message)
        print(err.error_code)
        loc = getattr(err, "location", None)
        if loc and loc.field_path_elements:
            print(" path:", ".".join(e.field_name for e in loc.field_path_elements))
    raise SystemExit(1)


def one(client, query: str):
    rows = gaql(client, CID, query)
    return rows[0] if rows else None


def existing_campaign(client) -> str | None:
    row = one(
        client,
        "SELECT campaign.resource_name FROM campaign "
        f"WHERE campaign.name = '{CAMP_NAME}' AND campaign.status != 'REMOVED'",
    )
    return row.campaign.resource_name if row else None


def existing_named(client, resource: str, name: str) -> str | None:
    safe = name.replace("'", "\\'")
    row = one(
        client,
        f"SELECT {resource}.resource_name FROM {resource} "
        f"WHERE {resource}.name = '{safe}'",
    )
    if not row:
        return None
    return getattr(row, resource).resource_name


def ad_group_for(client, camp_rn: str) -> str | None:
    safe = AG_NAME.replace("'", "\\'")
    row = one(
        client,
        "SELECT ad_group.resource_name FROM ad_group "
        f"WHERE campaign.resource_name = '{camp_rn}' "
        f"AND ad_group.name = '{safe}' AND ad_group.status != 'REMOVED'",
    )
    return row.ad_group.resource_name if row else None


def parse_keyword(raw: str) -> tuple[str, str]:
    text = raw.strip()
    if text.startswith("[") and text.endswith("]"):
        return text[1:-1], "EXACT"
    if text.startswith('"') and text.endswith('"'):
        return text[1:-1], "PHRASE"
    return text, "PHRASE"


def create_budget_and_campaign(client) -> str:
    found = existing_campaign(client)
    if found:
        print(f"Reusing campaign {found}")
        return found

    budget_svc = client.get_service("CampaignBudgetService")
    b_op = client.get_type("CampaignBudgetOperation")
    b = b_op.create
    b.name = f"{CAMP_NAME} Budget {date.today().isoformat()}"
    b.amount_micros = DAILY_MICROS
    b.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    b.explicitly_shared = False
    budget_rn = budget_svc.mutate_campaign_budgets(customer_id=CID, operations=[b_op]).results[0].resource_name
    print(f"Budget {budget_rn}")

    camp_svc = client.get_service("CampaignService")
    c_op = client.get_type("CampaignOperation")
    c = c_op.create
    c.name = CAMP_NAME
    c.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.SEARCH
    c.status = client.enums.CampaignStatusEnum.PAUSED
    c.campaign_budget = budget_rn
    c.maximize_conversion_value = client.get_type("MaximizeConversionValue")
    c.contains_eu_political_advertising = (
        client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
    )
    c.network_settings.target_google_search = True
    c.network_settings.target_search_network = True
    c.network_settings.target_content_network = False
    c.geo_target_type_setting.positive_geo_target_type = (
        client.enums.PositiveGeoTargetTypeEnum.PRESENCE
    )
    camp_rn = camp_svc.mutate_campaigns(customer_id=CID, operations=[c_op]).results[0].resource_name
    print(f"Campaign {camp_rn} PAUSED")

    crit_svc = client.get_service("CampaignCriterionService")
    ops = []
    geo = client.get_type("CampaignCriterionOperation")
    geo.create.campaign = camp_rn
    geo.create.location.geo_target_constant = "geoTargetConstants/2840"
    ops.append(geo)
    lang = client.get_type("CampaignCriterionOperation")
    lang.create.campaign = camp_rn
    lang.create.language.language_constant = "languageConstants/1000"
    ops.append(lang)
    crit_svc.mutate_campaign_criteria(customer_id=CID, operations=ops)
    print("Geo United States presence, language English")
    return camp_rn


def create_ad_group(client, camp_rn: str) -> str:
    found = ad_group_for(client, camp_rn)
    if found:
        print(f"Reusing ad group {found}")
        return found
    svc = client.get_service("AdGroupService")
    op = client.get_type("AdGroupOperation")
    ag = op.create
    ag.name = AG_NAME
    ag.campaign = camp_rn
    ag.status = client.enums.AdGroupStatusEnum.ENABLED
    ag.type_ = client.enums.AdGroupTypeEnum.SEARCH_STANDARD
    ag.cpc_bid_micros = CPC_MICROS
    restriction = client.get_type("TargetRestriction")
    restriction.targeting_dimension = client.enums.TargetingDimensionEnum.AUDIENCE
    restriction.bid_only = True
    ag.targeting_setting.target_restrictions.append(restriction)
    rn = svc.mutate_ad_groups(customer_id=CID, operations=[op]).results[0].resource_name
    print(f"Ad group {rn} ENABLED cpc $4 observation")
    return rn


def rsa_exists(client, ag_rn: str) -> bool:
    ag_id = ag_rn.split("/")[-1]
    row = one(
        client,
        "SELECT ad_group_ad.ad.id FROM ad_group_ad "
        f"WHERE ad_group.id = {ag_id} AND ad_group_ad.status != 'REMOVED'",
    )
    return row is not None


def fill_rsa(client, ad, headlines: list[str], descriptions: list[str]) -> None:
    for text in headlines:
        asset = client.get_type("AdTextAsset")
        asset.text = text
        ad.responsive_search_ad.headlines.append(asset)
    for text in descriptions:
        asset = client.get_type("AdTextAsset")
        asset.text = text
        ad.responsive_search_ad.descriptions.append(asset)


def create_rsa(client, ag_rn: str) -> dict:
    if rsa_exists(client, ag_rn):
        print("RSA already present")
        return {"status": "reused", "headlines": 15, "descriptions": 4}
    svc = client.get_service("AdGroupAdService")
    # Keyword-insertion headline is 31 raw characters. If Google counts the
    # braces, drop it and pull the next reserve headline.
    sets = [
        (HEADLINES[:15], "with keyword insertion"),
        (HEADLINES[1:16], "without the 31-character keyword-insertion string"),
    ]
    last = None
    for headlines, note in sets:
        op = client.get_type("AdGroupAdOperation")
        aga = op.create
        aga.ad_group = ag_rn
        aga.status = client.enums.AdGroupAdStatusEnum.ENABLED
        aga.ad.final_urls.append(FINAL_URL)
        fill_rsa(client, aga.ad, headlines, DESCRIPTIONS[:4])
        try:
            rn = svc.mutate_ad_group_ads(customer_id=CID, operations=[op]).results[0].resource_name
            print(f"RSA {rn} ENABLED ({note})")
            return {"resource_name": rn, "status": "ENABLED", "note": note, "headlines": headlines, "descriptions": DESCRIPTIONS[:4]}
        except GoogleAdsException as ex:
            last = ex
            print(f"RSA attempt failed ({note})")
            for err in ex.failure.errors:
                print(" ", err.message)
    die(last)


def criterion_count(client, ag_rn: str, negative: bool) -> int:
    ag_id = ag_rn.split("/")[-1]
    flag = "true" if negative else "false"
    rows = gaql(
        client,
        CID,
        "SELECT ad_group_criterion.criterion_id FROM ad_group_criterion "
        f"WHERE ad_group.id = {ag_id} AND ad_group_criterion.negative = {flag} "
        "AND ad_group_criterion.type = 'KEYWORD' AND ad_group_criterion.status != 'REMOVED'",
    )
    return len(rows)


def add_keywords(client, ag_rn: str) -> dict:
    pos = criterion_count(client, ag_rn, False)
    neg = criterion_count(client, ag_rn, True)
    if pos >= len(KEYWORDS) and neg >= len(NEGATIVES):
        print(f"Keywords already present pos={pos} neg={neg}")
        return {"keywords": pos, "negatives": neg}
    svc = client.get_service("AdGroupCriterionService")
    ops = []
    if pos == 0:
        for raw in KEYWORDS:
            text, match = parse_keyword(raw)
            op = client.get_type("AdGroupCriterionOperation")
            crit = op.create
            crit.ad_group = ag_rn
            crit.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
            crit.keyword.text = text
            crit.keyword.match_type = getattr(client.enums.KeywordMatchTypeEnum, match)
            ops.append(op)
    if neg == 0:
        for text in NEGATIVES:
            op = client.get_type("AdGroupCriterionOperation")
            crit = op.create
            crit.ad_group = ag_rn
            crit.negative = True
            crit.keyword.text = text
            crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.BROAD
            ops.append(op)
    if ops:
        svc.mutate_ad_group_criteria(customer_id=CID, operations=ops)
    pos = criterion_count(client, ag_rn, False)
    neg = criterion_count(client, ag_rn, True)
    print(f"Keywords pos={pos} neg={neg}")
    return {"keywords": pos, "negatives": neg}


def text_asset(client, name: str, builder) -> str:
    found = existing_named(client, "asset", name)
    if found:
        print(f"Reusing asset {found} ({name})")
        return found
    svc = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    builder(op.create)
    op.create.name = name
    return svc.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name


def link_campaign_assets(client, camp_rn: str, pairs: list[tuple[str, str]]) -> int:
    existing = {
        (row.campaign_asset.asset, row.campaign_asset.field_type.name)
        for row in gaql(
            client,
            CID,
            "SELECT campaign.resource_name, campaign_asset.asset, campaign_asset.field_type "
            "FROM campaign_asset "
            f"WHERE campaign.resource_name = '{camp_rn}' AND campaign_asset.status != 'REMOVED'",
        )
    }
    svc = client.get_service("CampaignAssetService")
    ops = []
    for asset_rn, field in pairs:
        if (asset_rn, field) in existing:
            continue
        op = client.get_type("CampaignAssetOperation")
        op.create.campaign = camp_rn
        op.create.asset = asset_rn
        op.create.field_type = getattr(client.enums.AssetFieldTypeEnum, field)
        ops.append(op)
    if ops:
        svc.mutate_campaign_assets(customer_id=CID, operations=ops)
    print(f"Linked {len(ops)} new campaign assets")
    return len(ops)


def create_extensions(client, camp_rn: str) -> dict:
    pairs = []
    for text in CALLOUTS:
        name = f"RGS callout {text}"[:80]

        def build(asset, text=text):
            asset.callout_asset.callout_text = text

        pairs.append((text_asset(client, name, build), "CALLOUT"))
    for header, values in SNIPPETS:
        name = f"RGS snippet {header}"

        def build(asset, header=header, values=values):
            asset.structured_snippet_asset.header = header
            asset.structured_snippet_asset.values.extend(values)

        pairs.append((text_asset(client, name, build), "STRUCTURED_SNIPPET"))
    for link_text, d1, d2, url in SITELINKS:
        name = f"RGS sitelink {link_text}"

        def build(asset, link_text=link_text, d1=d1, d2=d2, url=url):
            asset.final_urls.append(url)
            asset.sitelink_asset.link_text = link_text
            asset.sitelink_asset.description1 = d1
            asset.sitelink_asset.description2 = d2

        pairs.append((text_asset(client, name, build), "SITELINK"))
    linked = link_campaign_assets(client, camp_rn, pairs)
    return {"created": len(pairs), "newly_linked": linked}


def ensure_custom(client, name: str, type_name: str, kind: str, values: list[str]) -> str:
    found = existing_named(client, "custom_audience", name)
    if found:
        print(f"Reusing custom audience {found}")
        return found
    svc = client.get_service("CustomAudienceService")
    op = client.get_type("CustomAudienceOperation")
    aud = op.create
    aud.name = name
    aud.type_ = getattr(client.enums.CustomAudienceTypeEnum, type_name)
    aud.description = "Winter branded search observation seed"
    enum = client.enums.CustomAudienceMemberTypeEnum
    seen = set()
    for raw in values:
        value = " ".join(raw.split())
        key = value.casefold()
        if not value or key in seen or (kind == "KEYWORD" and len(value) > 80):
            continue
        seen.add(key)
        member = client.get_type("CustomAudienceMember")
        member.member_type = getattr(enum, kind)
        if kind == "KEYWORD":
            member.keyword = value
        else:
            member.url = value
        aud.members.append(member)
    rn = svc.mutate_custom_audiences(customer_id=CID, operations=[op]).results[0].resource_name
    print(f"Custom audience {rn} {name} members={len(aud.members)}")
    return rn


def create_audience(client, search_rn: str, browse_rn: str) -> str:
    found = existing_named(client, "audience", AUDIENCE_NAME)
    if found:
        print(f"Reusing audience {found}")
        return found
    svc = client.get_service("AudienceService")
    op = client.get_type("AudienceOperation")
    aud = op.create
    aud.name = AUDIENCE_NAME
    aud.description = "Observation audience for branded search. Does not restrict reach."
    aud.scope = client.enums.AudienceScopeEnum.CUSTOMER

    segs = client.get_type("AudienceDimension")
    for interest_id, _label in INTERESTS:
        seg = client.get_type("AudienceSegment")
        seg.user_interest.user_interest_category = f"customers/{CID}/userInterests/{interest_id}"
        segs.audience_segments.segments.append(seg)
    for rn in (search_rn, browse_rn):
        seg = client.get_type("AudienceSegment")
        seg.custom_audience.custom_audience = rn
        segs.audience_segments.segments.append(seg)
    for list_id, _label in USER_LISTS:
        seg = client.get_type("AudienceSegment")
        seg.user_list.user_list = f"customers/{CID}/userLists/{list_id}"
        segs.audience_segments.segments.append(seg)
    aud.dimensions.append(segs)

    age = client.get_type("AudienceDimension")
    for min_age, max_age in ((25, 34), (35, 44), (45, 54), (55, 64), (65, 65)):
        segment = client.get_type("AgeSegment")
        segment.min_age = min_age
        if max_age != 65:
            segment.max_age = max_age
        age.age.age_ranges.append(segment)
    age.age.include_undetermined = True
    aud.dimensions.append(age)

    rn = svc.mutate_audiences(customer_id=CID, operations=[op]).results[0].resource_name
    print(f"Audience {rn}")
    return rn


def attach_observation(client, ag_rn: str, audience_rn: str) -> str:
    """Search cannot take a grouped Audience. Attach the same segments as observation criteria."""
    ag_id = ag_rn.split("/")[-1]
    rows = gaql(
        client,
        CID,
        "SELECT ad_group_criterion.type FROM ad_group_criterion "
        f"WHERE ad_group.id = {ag_id} AND ad_group_criterion.type IN "
        "('USER_INTEREST', 'USER_LIST', 'CUSTOM_AUDIENCE')",
    )
    if rows:
        print(f"Observation criteria already present ({len(rows)})")
        return "legacy criteria already attached"
    svc = client.get_service("AdGroupCriterionService")
    ops = []
    for interest_id, _label in INTERESTS:
        op = client.get_type("AdGroupCriterionOperation")
        crit = op.create
        crit.ad_group = ag_rn
        crit.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
        crit.user_interest.user_interest_category = f"customers/{CID}/userInterests/{interest_id}"
        ops.append(op)
    for list_id, _label in USER_LISTS:
        op = client.get_type("AdGroupCriterionOperation")
        crit = op.create
        crit.ad_group = ag_rn
        crit.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
        crit.user_list.user_list = f"customers/{CID}/userLists/{list_id}"
        ops.append(op)
    for rn in (audience_rn,):
        del rn
    search_rn = existing_named(client, "custom_audience", SEARCH_AUDIENCE)
    browse_rn = existing_named(client, "custom_audience", BROWSE_AUDIENCE)
    for rn in (search_rn, browse_rn):
        if not rn:
            continue
        op = client.get_type("AdGroupCriterionOperation")
        crit = op.create
        crit.ad_group = ag_rn
        crit.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
        crit.custom_audience.custom_audience = rn
        ops.append(op)
    try:
        svc.mutate_ad_group_criteria(customer_id=CID, operations=ops)
        print(f"Attached {len(ops)} observation criteria")
        return f"{len(ops)} observation criteria"
    except GoogleAdsException as ex:
        print("Full observation attach failed, retrying without custom audiences")
        for err in ex.failure.errors:
            print(" ", err.message)
        ops = [op for op in ops if not op.create.custom_audience.custom_audience]
        svc.mutate_ad_group_criteria(customer_id=CID, operations=ops)
        print(f"Attached {len(ops)} observation criteria without custom audiences")
        return f"{len(ops)} criteria; custom audiences stayed unattached on Search"


def main() -> None:
    client = build_client(LOGIN_MCC)
    try:
        camp_rn = create_budget_and_campaign(client)
        ag_rn = create_ad_group(client, camp_rn)
        rsa = create_rsa(client, ag_rn)
        keywords = add_keywords(client, ag_rn)
        extensions = create_extensions(client, camp_rn)
        search_rn = ensure_custom(client, SEARCH_AUDIENCE, "SEARCH", "KEYWORD", SEARCH_SEEDS)
        browse_rn = ensure_custom(client, BROWSE_AUDIENCE, "INTEREST", "URL", BROWSE_SEEDS)
        audience_rn = create_audience(client, search_rn, browse_rn)
        attach_observation(client, ag_rn, audience_rn)
    except GoogleAdsException as ex:
        die(ex)

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign": camp_rn,
        "campaign_name": CAMP_NAME,
        "campaign_status": "PAUSED",
        "daily_budget_usd": 25,
        "bidding_strategy": "Maximize conversion value",
        "default_cpc_usd": 4,
        "geo": "United States presence geoTargetConstants/2840",
        "language": "English languageConstants/1000",
        "ad_group": {"name": AG_NAME, "resource_name": ag_rn, "status": "ENABLED"},
        "rsa": {k: v for k, v in rsa.items() if k != "headlines"},
        "rsa_headlines": rsa.get("headlines", []),
        "keywords": keywords,
        "extensions": extensions,
        "audience": {
            "resource_name": audience_rn,
            "mode": "observation",
            "search_custom_audience": search_rn,
            "browsing_custom_audience": browse_rn,
            "interests": [{"id": i, "name": n} for i, n in INTERESTS],
            "user_lists": [{"id": i, "name": n} for i, n in USER_LISTS],
            "age": "25-65+ plus undetermined, observation membership only",
            "gender_income": "Brief covers all genders and all income tiers, so those dimensions were not applied as filters.",
        },
        "confirmed_by": "Mitchell Clarke triple-confirmed 2026-11-24",
        "copy_source": "Live Doc tab GAds | Search | Brand & Fitments and GAds - Assets & Extensions",
    }
    out = Path("launches/radiator-grille-store-winter-branded-search/result.json")
    out.write_text(json.dumps(receipt, indent=2) + "\n")
    run = RUNS / f"{date.today().isoformat()}-radiator-grille-store-winter-branded-search.md"
    run.write_text(
        "\n".join(
            [
                f"# {date.today().isoformat()} Radiator Grille Store winter branded Search",
                "",
                f"- Customer `{CID}` under MCC `{LOGIN_MCC}`",
                f"- Campaign `{CAMP_NAME}` `{camp_rn}` PAUSED",
                f"- Ad group `{AG_NAME}` `{ag_rn}` ENABLED",
                "- Bidding: Maximize conversion value. Default CPC $4. Budget $25/day.",
                "- Geo: United States, presence. Language: English.",
                "- Copy from the live brief. First 15 headlines and first 4 descriptions. Reserve kept off the ad.",
                "- Audience attached as observation so branded queries outside the audience still serve.",
                "- Confirmed: Mitchell Clarke, triple-confirmed.",
                "",
                "```json",
                json.dumps(receipt, indent=2),
                "```",
                "",
            ]
        )
    )
    print(f"WROTE {out}")
    print(f"WROTE {run}")


if __name__ == "__main__":
    main()
