"""Google Ads campaign writers. Create paused. Never invent geo, copy, bids, or asset files."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from gads_client import digits_only

CTA_KEYS = {
    "LEARN_MORE",
    "GET_QUOTE",
    "APPLY_NOW",
    "SIGN_UP",
    "CONTACT_US",
    "SUBSCRIBE",
    "DOWNLOAD",
    "BOOK_NOW",
    "SHOP_NOW",
    "BUY_NOW",
    "DONATE_NOW",
    "ORDER_NOW",
    "PLAY_NOW",
    "SEE_MORE",
    "START_NOW",
    "VISIT_SITE",
    "WATCH_NOW",
}

WRITABLE = {
    "search",
    "display",
    "shopping",
    "video",
    "pmax",
    "dgen",
    "app",
    "hotel",
    "travel",
}
REFUSED = {
    "smart": "Smart campaigns need a Business Profile location flow this writer does not invent. Use search or pmax.",
    "local": "Local campaigns are retired in the API. Use pmax.",
    "local_services": "Local Services campaigns are not created through CampaignService.",
}
ALIASES = {
    "performance_max": "pmax",
    "performancemax": "pmax",
    "demand_gen": "dgen",
    "demandgen": "dgen",
    "discovery": "dgen",
    "youtube": "video",
    "app_campaign": "app",
    "multi_channel": "app",
}


def die(msg: str) -> None:
    sys.exit(msg)


def campaign_type(camp: dict) -> str:
    raw = str(camp.get("type") or "").lower().strip()
    return ALIASES.get(raw, raw)


def dollars_to_micros(value) -> int:
    return int(round(float(value) * 1_000_000))


def default_cpc_micros(camp: dict, plan: dict | None) -> int | None:
    """Mitchell-supplied fallback. Ad group bids override this. Never invent $1."""
    sources = [camp]
    if plan:
        gads = ((plan.get("accounts") or {}).get("google_ads") or {})
        sources.append(gads)
        sources.append(plan)
    for source in sources:
        if not isinstance(source, dict):
            continue
        if source.get("default_cpc_micros") is not None:
            return int(source["default_cpc_micros"])
        if source.get("default_cpc") is not None:
            return dollars_to_micros(source["default_cpc"])
    return None


def ad_group_cpc_micros(ag: dict, camp: dict, plan: dict | None) -> int:
    if ag.get("cpc_bid_micros") is not None:
        return int(ag["cpc_bid_micros"])
    if ag.get("cpc_bid") is not None:
        return dollars_to_micros(ag["cpc_bid"])
    fallback = default_cpc_micros(camp, plan)
    if fallback is None:
        die(
            f"ad group {ag.get('name')!r} has no CPC and the plan has no default_cpc. "
            "Ask Mitchell. Do not assume $1."
        )
    return fallback


def budget_micros(camp: dict) -> int:
    if camp.get("daily_budget_micros") is not None:
        return int(camp["daily_budget_micros"])
    if camp.get("daily_budget") is None:
        die(f"campaign {camp.get('name')!r} needs daily_budget or daily_budget_micros")
    return dollars_to_micros(camp["daily_budget"])


def texts(value) -> list[str]:
    out = []
    for item in value or []:
        if isinstance(item, dict):
            text = str(item.get("text") or "").strip()
        else:
            text = str(item or "").strip()
        if text:
            out.append(text)
    return out


def require_texts(items: list[str], min_n: int, max_n: int, max_len: int, label: str) -> list[str]:
    """Use the first max_n texts. Later ones stay in the brief as reserve."""
    if len(items) < min_n:
        die(f"{label}: need at least {min_n}, got {len(items)}")
    chosen = items[:max_n]
    for text in chosen:
        if len(text) > max_len:
            die(f"{label}: {text!r} is {len(text)} chars (max {max_len})")
    return chosen


def require_short(text: str, max_len: int, label: str) -> str:
    text = (text or "").strip()
    if not text:
        die(f"{label} is required")
    if len(text) > max_len:
        die(f"{label}: {len(text)} chars (max {max_len})")
    return text


def merged(parent: dict, key: str, fields: tuple[str, ...]) -> dict:
    nested = parent.get(key) or {}
    if not isinstance(nested, dict):
        die(f"{key} must be an object")
    block = dict(nested)
    for field in fields:
        if block.get(field) in (None, "", []) and parent.get(field) not in (None, "", []):
            block[field] = parent[field]
    return block


def final_urls(*sources: dict) -> list[str]:
    for source in sources:
        urls = [str(u).strip() for u in (source or {}).get("final_urls") or [] if str(u).strip()]
        if urls:
            return urls
    return []


def image_refs(images: dict | None, key: str) -> list[str]:
    if not images:
        return []
    val = images.get(key) or images.get(f"{key}_images") or []
    if isinstance(val, str):
        val = [val]
    return [str(x).strip() for x in val if str(x).strip()]


def resolve_path(plan_dir: Path, ref: str) -> Path:
    path = Path(ref)
    if not path.is_absolute():
        path = plan_dir / ref
    if not path.is_file():
        die(f"asset file not found: {ref}")
    if path.stat().st_size <= 0:
        die(f"asset file is empty: {ref}")
    if path.stat().st_size > 5_000_000:
        die(f"asset file over 5MB: {ref}")
    return path


def check_images(plan_dir: Path, images: dict | None, required: tuple[str, ...], label: str) -> None:
    if required and not images:
        die(f"{label} needs images ({', '.join(required)}) — paths or customers/…/assets/… resource names")
    for key in required:
        refs = image_refs(images, key)
        if not refs:
            die(f"{label} needs images.{key}")
        for ref in refs:
            if not ref.startswith("customers/"):
                resolve_path(plan_dir, ref)
    if images:
        for key in ("marketing", "square", "logo", "portrait"):
            for ref in image_refs(images, key):
                if not ref.startswith("customers/"):
                    resolve_path(plan_dir, ref)


def cta_key(value: str) -> str:
    key = str(value or "").upper().replace("-", "_").replace(" ", "_")
    if key not in CTA_KEYS:
        die(f"call_to_action {value!r} is not a Google Ads CTA. Use one of: {', '.join(sorted(CTA_KEYS))}")
    return key


def youtube_id(value: str) -> str:
    raw = str(value or "").strip()
    if re.fullmatch(r"[\w-]{11}", raw):
        return raw
    match = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([\w-]{11})", raw)
    if not match:
        die(f"not a YouTube id or URL: {value!r}")
    return match.group(1)


def require_name_budget_geo(camp: dict) -> None:
    if not camp.get("name"):
        die("campaign.name is required")
    budget_micros(camp)
    geo_ids = camp.get("geo_target_constant_ids") or []
    proximity = camp.get("proximity") or []
    if not geo_ids and not proximity:
        die(
            f"campaign {camp['name']!r} has no geo_target_constant_ids or proximity — "
            "will not write national by default"
        )
    for row in proximity:
        if row.get("lat") is None or row.get("lon") is None or row.get("radius_miles") is None:
            die(f"campaign {camp['name']!r} proximity row needs lat, lon, and radius_miles")


def validate_campaign(camp: dict, plan_dir: Path, plan: dict | None = None) -> None:
    ctype = campaign_type(camp)
    if ctype in REFUSED:
        die(f"campaign type {ctype!r}: {REFUSED[ctype]}")
    if ctype not in WRITABLE:
        die(
            "campaign type {0!r} is not a Google Ads writer type. "
            "Writable: {1}".format(ctype, ", ".join(sorted(WRITABLE)))
        )
    require_name_budget_geo(camp)
    if default_cpc_micros(camp, plan) is None:
        die(
            f"campaign {camp['name']!r} needs default_cpc (dollars) on the plan "
            "or accounts.google_ads. Ask Mitchell — do not assume $1."
        )
    {
        "search": _validate_search,
        "display": _validate_display,
        "shopping": _validate_shopping,
        "video": _validate_video,
        "pmax": _validate_pmax,
        "dgen": _validate_dgen,
        "app": _validate_app,
        "hotel": _validate_hotel,
        "travel": _validate_travel,
    }[ctype](camp, plan_dir)
    if ctype != "search":
        for ag in camp.get("ad_groups") or []:
            if ag.get("keywords"):
                die(f"ad group {ag.get('name')!r} has keywords — those belong on a search campaign")


def _validate_search(camp: dict, plan_dir: Path) -> None:
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups:
        die(f"campaign {camp['name']!r} has no ad_groups")
    for ag in ad_groups:
        kws = ag.get("keywords") or []
        rsa = ag.get("rsa") or {}
        heads = texts(rsa.get("headlines"))
        descs = texts(rsa.get("descriptions"))
        urls = final_urls(rsa, ag, camp)
        if not kws:
            die(f"ad group {ag.get('name')!r} has no keywords")
        require_texts(heads, 3, 15, 30, f"ad group {ag.get('name')!r} headlines")
        require_texts(descs, 2, 4, 90, f"ad group {ag.get('name')!r} descriptions")
        if not urls:
            die(f"ad group {ag.get('name')!r} has no final URL")


def _validate_display(camp: dict, plan_dir: Path) -> None:
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups:
        die(f"campaign {camp['name']!r} has no ad_groups")
    fields = ("headlines", "long_headline", "descriptions", "business_name", "final_urls", "images", "call_to_action")
    for ag in ad_groups:
        if not ag.get("name"):
            die("display ad group name is required")
        rda = merged(ag, "rda", fields)
        heads = require_texts(texts(rda.get("headlines")), 1, 5, 30, f"{ag['name']} headlines")
        require_short(str(rda.get("long_headline") or ""), 90, f"{ag['name']} long_headline")
        require_texts(texts(rda.get("descriptions")), 1, 5, 90, f"{ag['name']} descriptions")
        require_short(str(rda.get("business_name") or ""), 25, f"{ag['name']} business_name")
        if not final_urls(rda, ag, camp):
            die(f"{ag['name']} has no final URL")
        if heads and rda.get("keywords"):
            die(f"{ag['name']}: keywords belong on search campaigns")
        check_images(plan_dir, rda.get("images"), ("marketing", "square"), ag["name"])


def _validate_shopping(camp: dict, plan_dir: Path) -> None:
    if not str(camp.get("merchant_id") or "").strip():
        die(f"campaign {camp['name']!r} needs merchant_id from the Merchant Center link")
    if not str(camp.get("feed_label") or "").strip():
        die(f"campaign {camp['name']!r} needs feed_label (Merchant Center feed label)")
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups:
        die(f"campaign {camp['name']!r} has no ad_groups")
    for ag in ad_groups:
        if not ag.get("name"):
            die("shopping ad group name is required")


def _validate_video(camp: dict, plan_dir: Path) -> None:
    subtype = str(camp.get("subtype") or "VIDEO_ACTION").upper()
    if subtype not in ("VIDEO_ACTION", "VIDEO_NON_SKIPPABLE"):
        die(
            f"video subtype {subtype!r} is not written. "
            "Use VIDEO_ACTION (responsive) or VIDEO_NON_SKIPPABLE."
        )
    if subtype == "VIDEO_NON_SKIPPABLE" and camp.get("target_cpm_micros") is None:
        die(f"campaign {camp['name']!r} VIDEO_NON_SKIPPABLE needs target_cpm_micros")
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups:
        die(f"campaign {camp['name']!r} has no ad_groups")
    fields = (
        "headlines",
        "long_headlines",
        "descriptions",
        "business_name",
        "final_urls",
        "youtube_video_ids",
        "call_to_action",
        "action_headline",
        "images",
    )
    for ag in ad_groups:
        if not ag.get("name"):
            die("video ad group name is required")
        block = merged(ag, "video_ad", fields)
        if not final_urls(block, ag, camp):
            die(f"{ag['name']} has no final URL")
        ids = block.get("youtube_video_ids") or []
        if not ids:
            die(f"{ag['name']} needs youtube_video_ids")
        for item in ids:
            youtube_id(item if isinstance(item, str) else item.get("id") or item.get("url") or "")
        if subtype == "VIDEO_ACTION":
            require_texts(texts(block.get("headlines")), 1, 5, 30, f"{ag['name']} headlines")
            require_texts(texts(block.get("long_headlines")), 1, 5, 90, f"{ag['name']} long_headlines")
            require_texts(texts(block.get("descriptions")), 1, 5, 90, f"{ag['name']} descriptions")
            require_short(str(block.get("business_name") or ""), 25, f"{ag['name']} business_name")
            require_short(str(block.get("call_to_action") or ""), 15, f"{ag['name']} call_to_action")
        else:
            require_short(str(block.get("action_headline") or ""), 15, f"{ag['name']} action_headline")
            cta_key(str(block.get("call_to_action") or ""))
        if block.get("images"):
            check_images(plan_dir, block.get("images"), (), ag["name"])


def _pmax_groups(camp: dict) -> list[dict]:
    groups = camp.get("asset_groups")
    if groups:
        return groups
    if any(camp.get(k) for k in ("headlines", "final_urls", "descriptions", "images")):
        return [
            {
                "name": camp["name"],
                "final_urls": camp.get("final_urls"),
                "headlines": camp.get("headlines"),
                "long_headlines": camp.get("long_headlines"),
                "descriptions": camp.get("descriptions"),
                "business_name": camp.get("business_name"),
                "images": camp.get("images"),
            }
        ]
    return []


def _validate_pmax(camp: dict, plan_dir: Path) -> None:
    groups = _pmax_groups(camp)
    if not groups:
        die(f"campaign {camp['name']!r} has no asset_groups")
    for group in groups:
        label = group.get("name") or camp["name"]
        require_texts(texts(group.get("headlines")), 3, 15, 30, f"{label} headlines")
        require_texts(texts(group.get("long_headlines")), 1, 5, 90, f"{label} long_headlines")
        require_texts(texts(group.get("descriptions")), 2, 5, 90, f"{label} descriptions")
        require_short(str(group.get("business_name") or camp.get("business_name") or ""), 25, f"{label} business_name")
        if not final_urls(group, camp):
            die(f"{label} has no final URL")
        check_images(plan_dir, group.get("images") or camp.get("images"), ("marketing", "square", "logo"), label)


def _validate_dgen(camp: dict, plan_dir: Path) -> None:
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups:
        die(f"campaign {camp['name']!r} has no ad_groups")
    fields = ("headlines", "descriptions", "business_name", "final_urls", "images", "call_to_action", "format")
    for ag in ad_groups:
        if not ag.get("name"):
            die("demand gen ad group name is required")
        block = merged(ag, "demand_gen", fields)
        fmt = str(block.get("format") or "multi_asset").lower()
        if fmt not in ("multi_asset", "video"):
            die(f"{ag['name']} demand gen format must be multi_asset or video")
        require_texts(texts(block.get("headlines")), 1, 5, 40, f"{ag['name']} headlines")
        require_texts(texts(block.get("descriptions")), 1, 5, 90, f"{ag['name']} descriptions")
        require_short(str(block.get("business_name") or ""), 25, f"{ag['name']} business_name")
        if not final_urls(block, ag, camp):
            die(f"{ag['name']} has no final URL")
        if fmt == "multi_asset":
            check_images(plan_dir, block.get("images"), ("marketing", "square", "logo"), ag["name"])
        else:
            ids = block.get("youtube_video_ids") or ag.get("youtube_video_ids") or []
            if not ids:
                die(f"{ag['name']} video demand gen needs youtube_video_ids")
            for item in ids:
                youtube_id(item if isinstance(item, str) else "")
            require_texts(texts(block.get("long_headlines") or ag.get("long_headlines")), 1, 5, 90, f"{ag['name']} long_headlines")
            cta_key(str(block.get("call_to_action") or ""))


APP_GOALS = {
    "OPTIMIZE_INSTALLS_TARGET_INSTALL_COST",
    "OPTIMIZE_IN_APP_CONVERSIONS_TARGET_INSTALL_COST",
    "OPTIMIZE_IN_APP_CONVERSIONS_TARGET_CONVERSION_COST",
    "OPTIMIZE_RETURN_ON_ADVERTISING_SPEND",
    "OPTIMIZE_PRE_REGISTRATION_CONVERSION_VOLUME",
    "OPTIMIZE_INSTALLS_WITHOUT_TARGET_INSTALL_COST",
    "OPTIMIZE_IN_APP_CONVERSIONS_WITHOUT_TARGET_CPA",
    "OPTIMIZE_TOTAL_VALUE_WITHOUT_TARGET_ROAS",
}


def _validate_app(camp: dict, plan_dir: Path) -> None:
    if not str(camp.get("app_id") or "").strip():
        die(f"campaign {camp['name']!r} needs app_id")
    store = str(camp.get("app_store") or "").upper()
    if store not in ("GOOGLE_APP_STORE", "APPLE_APP_STORE"):
        die(f"campaign {camp['name']!r} app_store must be GOOGLE_APP_STORE or APPLE_APP_STORE")
    goal = str(camp.get("bidding_strategy_goal_type") or "OPTIMIZE_INSTALLS_WITHOUT_TARGET_INSTALL_COST")
    if goal not in APP_GOALS:
        die(f"campaign {camp['name']!r} bidding_strategy_goal_type {goal!r} is not an app campaign goal")
    needs_cpa = goal in {
        "OPTIMIZE_INSTALLS_TARGET_INSTALL_COST",
        "OPTIMIZE_IN_APP_CONVERSIONS_TARGET_INSTALL_COST",
        "OPTIMIZE_IN_APP_CONVERSIONS_TARGET_CONVERSION_COST",
    }
    if needs_cpa and camp.get("target_cpa_micros") is None and camp.get("target_cpa") is None:
        die(f"campaign {camp['name']!r} goal {goal} needs target_cpa or target_cpa_micros")
    if goal == "OPTIMIZE_RETURN_ON_ADVERTISING_SPEND" and camp.get("target_roas") is None:
        die(f"campaign {camp['name']!r} goal {goal} needs target_roas")
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups:
        die(f"campaign {camp['name']!r} has no ad_groups")
    for ag in ad_groups:
        if not ag.get("name"):
            die("app ad group name is required")
        block = merged(ag, "app_ad", ("headlines", "descriptions", "images", "youtube_video_ids"))
        require_texts(texts(block.get("headlines")), 2, 5, 30, f"{ag['name']} headlines")
        require_texts(texts(block.get("descriptions")), 1, 5, 90, f"{ag['name']} descriptions")
        if block.get("images"):
            check_images(plan_dir, block.get("images"), (), ag["name"])
        for item in block.get("youtube_video_ids") or []:
            youtube_id(item if isinstance(item, str) else "")


def _validate_hotel(camp: dict, plan_dir: Path) -> None:
    if not str(camp.get("hotel_center_id") or "").strip():
        die(f"campaign {camp['name']!r} needs hotel_center_id")
    if camp.get("cpc_bid_ceiling_micros") is None:
        die(f"campaign {camp['name']!r} needs cpc_bid_ceiling_micros")
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups:
        die(f"campaign {camp['name']!r} has no ad_groups")
    for ag in ad_groups:
        if not ag.get("name"):
            die("hotel ad group name is required")
        if ag.get("percent_cpc_bid_micros") is None:
            die(f"ad group {ag['name']!r} needs percent_cpc_bid_micros")


def _validate_travel(camp: dict, plan_dir: Path) -> None:
    if not str(camp.get("travel_account_id") or "").strip():
        die(f"campaign {camp['name']!r} needs travel_account_id")
    ad_groups = camp.get("ad_groups") or []
    if not ad_groups or not any(ag.get("name") for ag in ad_groups):
        die(f"campaign {camp['name']!r} has no ad_groups")


def summary_lines(camp: dict) -> list[str]:
    ctype = campaign_type(camp)
    lines = [
        f"  campaign type={ctype} name={camp.get('name')!r} "
        f"budget_micros={budget_micros(camp)} geo_ids={camp.get('geo_target_constant_ids')}"
    ]
    if ctype == "search":
        for ag in camp.get("ad_groups") or []:
            rsa = ag.get("rsa") or {}
            lines.append(
                f"    ad_group={ag.get('name')!r} kws={len(ag.get('keywords') or [])} "
                f"headlines={len(texts(rsa.get('headlines')))} "
                f"descriptions={len(texts(rsa.get('descriptions')))}"
            )
    elif ctype == "pmax":
        for group in _pmax_groups(camp):
            lines.append(
                f"    asset_group={group.get('name') or camp.get('name')!r} "
                f"headlines={len(texts(group.get('headlines')))}"
            )
    else:
        for ag in camp.get("ad_groups") or []:
            lines.append(f"    ad_group={ag.get('name')!r}")
    return lines


def execute(client, cid: str, camp: dict, created: dict, plan_dir: Path, plan: dict | None = None) -> None:
    ctype = campaign_type(camp)
    fn = {
        "search": execute_search,
        "display": execute_display,
        "shopping": execute_shopping,
        "video": execute_video,
        "pmax": execute_pmax,
        "dgen": execute_dgen,
        "app": execute_app,
        "hotel": execute_hotel,
        "travel": execute_travel,
    }[ctype]
    if ctype in ("search", "shopping"):
        fn(client, cid, camp, created, plan_dir, plan)
    else:
        fn(client, cid, camp, created, plan_dir)


def match_enum(client, match: str):
    mt = client.enums.KeywordMatchTypeEnum
    key = str(match or "PHRASE").upper()
    if key not in ("BROAD", "PHRASE", "EXACT"):
        die(f"unknown keyword match type {match!r}")
    return getattr(mt, key)


def _paused_eu(client, campaign) -> None:
    campaign.status = client.enums.CampaignStatusEnum.PAUSED
    campaign.contains_eu_political_advertising = (
        client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
    )


def create_budget(client, cid: str, camp: dict, created: dict, shared: bool) -> str:
    budget_svc = client.get_service("CampaignBudgetService")
    budget_op = client.get_type("CampaignBudgetOperation")
    budget = budget_op.create
    budget.name = f"{camp['name']} Budget"
    budget.amount_micros = budget_micros(camp)
    budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    budget.explicitly_shared = shared
    resource = budget_svc.mutate_campaign_budgets(
        customer_id=cid, operations=[budget_op]
    ).results[0].resource_name
    created.setdefault("campaign_budgets", []).append(resource)
    return resource


def add_criteria(client, cid: str, camp: dict, camp_rn: str, created: dict) -> None:
    cc_svc = client.get_service("CampaignCriterionService")
    ops = []
    for geo_id in camp["geo_target_constant_ids"]:
        op = client.get_type("CampaignCriterionOperation")
        geo = op.create
        geo.campaign = camp_rn
        geo.location.geo_target_constant = f"geoTargetConstants/{digits_only(str(geo_id))}"
        ops.append(op)
    for row in camp.get("proximity") or []:
        op = client.get_type("CampaignCriterionOperation")
        prox = op.create
        prox.campaign = camp_rn
        prox.proximity.geo_point.latitude_in_micro_degrees = int(round(float(row["lat"]) * 1_000_000))
        prox.proximity.geo_point.longitude_in_micro_degrees = int(round(float(row["lon"]) * 1_000_000))
        prox.proximity.radius = float(row["radius_miles"])
        prox.proximity.radius_units = client.enums.ProximityRadiusUnitsEnum.MILES
        ops.append(op)
    for lang_id in camp.get("language_constant_ids") or []:
        op = client.get_type("CampaignCriterionOperation")
        lang = op.create
        lang.campaign = camp_rn
        lang.language.language_constant = f"languageConstants/{digits_only(str(lang_id))}"
        ops.append(op)
    for term in camp.get("negative_keywords") or []:
        op = client.get_type("CampaignCriterionOperation")
        negative = op.create
        negative.campaign = camp_rn
        negative.negative = True
        negative.keyword.text = term["text"] if isinstance(term, dict) else term
        match = term.get("match_type", "BROAD") if isinstance(term, dict) else "BROAD"
        negative.keyword.match_type = match_enum(client, match)
        ops.append(op)
    if not ops:
        return
    res = cc_svc.mutate_campaign_criteria(customer_id=cid, operations=ops)
    created.setdefault("campaign_criteria", []).extend(r.resource_name for r in res.results)


def _mutate_assets(client, cid: str, ops: list, created: dict) -> list[str]:
    if not ops:
        return []
    svc = client.get_service("AssetService")
    res = svc.mutate_assets(customer_id=cid, operations=ops)
    names = [row.resource_name for row in res.results]
    created.setdefault("assets", []).extend(names)
    return names


def upload_images(client, cid: str, plan_dir: Path, refs: list[str], created: dict, label: str) -> list[str]:
    preexisting = []
    ops = []
    for ref in refs:
        if ref.startswith("customers/"):
            preexisting.append(ref)
            continue
        path = resolve_path(plan_dir, ref)
        op = client.get_type("AssetOperation")
        op.create.name = f"{label} {path.name}"[:255]
        op.create.image_asset.data = path.read_bytes()
        ops.append(op)
    return preexisting + _mutate_assets(client, cid, ops, created)


def upload_texts(client, cid: str, values: list[str], created: dict, label: str) -> list[str]:
    ops = []
    for i, text in enumerate(values, start=1):
        op = client.get_type("AssetOperation")
        op.create.name = f"{label} {i}"[:255]
        op.create.text_asset.text = text
        ops.append(op)
    return _mutate_assets(client, cid, ops, created)


def upload_cta(client, cid: str, label: str, created: dict) -> str:
    key = cta_key(label)
    op = client.get_type("AssetOperation")
    op.create.name = f"cta {key}"[:255]
    op.create.call_to_action_asset.call_to_action = getattr(client.enums.CallToActionTypeEnum, key)
    return _mutate_assets(client, cid, [op], created)[0]


def upload_videos(client, cid: str, ids: list, created: dict) -> list[str]:
    ops = []
    for item in ids:
        yid = youtube_id(item if isinstance(item, str) else item.get("id") or item.get("url") or "")
        op = client.get_type("AssetOperation")
        op.create.name = f"youtube {yid}"
        op.create.youtube_video_asset.youtube_video_id = yid
        ops.append(op)
    return _mutate_assets(client, cid, ops, created)


def _append_texts(client, repeated, values: list[str]) -> None:
    for text in values:
        asset = client.get_type("AdTextAsset")
        asset.text = text
        repeated.append(asset)


def _append_images(client, repeated, resource_names: list[str]) -> None:
    for resource in resource_names:
        image = client.get_type("AdImageAsset")
        image.asset = resource
        repeated.append(image)


def _new_campaign(client, cid: str, camp: dict, channel: str, budget_rn: str, created: dict):
    camp_svc = client.get_service("CampaignService")
    camp_op = client.get_type("CampaignOperation")
    campaign = camp_op.create
    campaign.name = camp["name"]
    campaign.advertising_channel_type = getattr(client.enums.AdvertisingChannelTypeEnum, channel)
    campaign.campaign_budget = budget_rn
    _paused_eu(client, campaign)
    return camp_svc, camp_op, campaign


def _commit_campaign(camp_svc, cid: str, camp_op, created: dict) -> str:
    resource = camp_svc.mutate_campaigns(customer_id=cid, operations=[camp_op]).results[0].resource_name
    created.setdefault("campaigns", []).append(resource)
    return resource


def _ad_group(
    client,
    cid: str,
    name: str,
    camp_rn: str,
    created: dict,
    type_name: str | None = None,
    cpc_bid_micros: int | None = None,
    cpm_bid_micros: int | None = None,
    percent_cpc_bid_micros: int | None = None,
):
    ag_svc = client.get_service("AdGroupService")
    ag_op = client.get_type("AdGroupOperation")
    group = ag_op.create
    group.name = name
    group.campaign = camp_rn
    group.status = client.enums.AdGroupStatusEnum.PAUSED
    if type_name:
        group.type_ = getattr(client.enums.AdGroupTypeEnum, type_name)
    if cpc_bid_micros is not None:
        group.cpc_bid_micros = int(cpc_bid_micros)
    if cpm_bid_micros is not None:
        group.cpm_bid_micros = int(cpm_bid_micros)
    if percent_cpc_bid_micros is not None:
        group.percent_cpc_bid_micros = int(percent_cpc_bid_micros)
    resource = ag_svc.mutate_ad_groups(customer_id=cid, operations=[ag_op]).results[0].resource_name
    created.setdefault("ad_groups", []).append(resource)
    return resource


def execute_search(client, cid: str, camp: dict, created: dict, plan_dir: Path, plan: dict | None = None) -> None:
    # Shared=true matches the original Search writer (API default when unset was true).
    # Keep explicitly_shared unset so existing Search creates do not change shape,
    # except we still set it only when we must. Search historically omitted the field.
    budget_svc = client.get_service("CampaignBudgetService")
    budget_op = client.get_type("CampaignBudgetOperation")
    budget = budget_op.create
    budget.name = f"{camp['name']} Budget"
    budget.amount_micros = budget_micros(camp)
    budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    budget_rn = budget_svc.mutate_campaign_budgets(
        customer_id=cid, operations=[budget_op]
    ).results[0].resource_name
    created.setdefault("campaign_budgets", []).append(budget_rn)

    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "SEARCH", budget_rn, created)
    campaign.manual_cpc = client.get_type("ManualCpc")
    campaign.network_settings.target_google_search = True
    campaign.network_settings.target_search_network = True
    campaign.network_settings.target_content_network = False
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)

    agc_svc = client.get_service("AdGroupCriterionService")
    aga_svc = client.get_service("AdGroupAdService")
    for ag in camp["ad_groups"]:
        ag_svc = client.get_service("AdGroupService")
        ag_op = client.get_type("AdGroupOperation")
        group = ag_op.create
        group.name = ag["name"]
        group.campaign = camp_rn
        group.type_ = client.enums.AdGroupTypeEnum.SEARCH_STANDARD
        group.status = client.enums.AdGroupStatusEnum.PAUSED
        group.cpc_bid_micros = ad_group_cpc_micros(ag, camp, plan)
        ag_rn = ag_svc.mutate_ad_groups(customer_id=cid, operations=[ag_op]).results[0].resource_name
        created.setdefault("ad_groups", []).append(ag_rn)

        kw_ops = []
        for kw in ag["keywords"]:
            text = kw["text"] if isinstance(kw, dict) else kw
            match = kw.get("match_type", "PHRASE") if isinstance(kw, dict) else "PHRASE"
            op = client.get_type("AdGroupCriterionOperation")
            criterion = op.create
            criterion.ad_group = ag_rn
            criterion.status = client.enums.AdGroupCriterionStatusEnum.PAUSED
            criterion.keyword.text = text
            criterion.keyword.match_type = match_enum(client, match)
            kw_ops.append(op)
        kw_res = agc_svc.mutate_ad_group_criteria(customer_id=cid, operations=kw_ops)
        created.setdefault("ad_group_criteria", []).extend(r.resource_name for r in kw_res.results)

        rsa = ag["rsa"]
        headlines = texts(rsa.get("headlines"))[:15]
        descriptions = texts(rsa.get("descriptions"))[:4]
        urls = final_urls(rsa, ag)
        aga_op = client.get_type("AdGroupAdOperation")
        aga = aga_op.create
        aga.ad_group = ag_rn
        aga.status = client.enums.AdGroupAdStatusEnum.PAUSED
        ad = aga.ad
        for url in urls:
            ad.final_urls.append(url)
        _append_texts(client, ad.responsive_search_ad.headlines, headlines)
        _append_texts(client, ad.responsive_search_ad.descriptions, descriptions)
        if rsa.get("path1"):
            ad.responsive_search_ad.path1 = rsa["path1"]
        if rsa.get("path2"):
            ad.responsive_search_ad.path2 = rsa["path2"]
        aga_res = aga_svc.mutate_ad_group_ads(customer_id=cid, operations=[aga_op])
        created.setdefault("ad_group_ads", []).append(aga_res.results[0].resource_name)


def _paused_ad(client, ag_rn: str, urls: list[str]):
    aga_op = client.get_type("AdGroupAdOperation")
    aga = aga_op.create
    aga.ad_group = ag_rn
    aga.status = client.enums.AdGroupAdStatusEnum.PAUSED
    for url in urls:
        aga.ad.final_urls.append(url)
    return aga_op, aga


def _commit_ad(client, cid: str, aga_op, created: dict) -> None:
    svc = client.get_service("AdGroupAdService")
    res = svc.mutate_ad_group_ads(customer_id=cid, operations=[aga_op])
    created.setdefault("ad_group_ads", []).append(res.results[0].resource_name)


def execute_display(client, cid: str, camp: dict, created: dict, plan_dir: Path) -> None:
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "DISPLAY", budget_rn, created)
    campaign.maximize_conversions = client.get_type("MaximizeConversions")
    campaign.network_settings.target_google_search = False
    campaign.network_settings.target_search_network = False
    campaign.network_settings.target_content_network = True
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    fields = ("headlines", "long_headline", "descriptions", "business_name", "final_urls", "images", "call_to_action")
    for ag in camp["ad_groups"]:
        ag_rn = _ad_group(client, cid, ag["name"], camp_rn, created, "DISPLAY_STANDARD")
        rda = merged(ag, "rda", fields)
        images = rda.get("images") or {}
        marketing = upload_images(client, cid, plan_dir, image_refs(images, "marketing"), created, ag["name"])
        square = upload_images(client, cid, plan_dir, image_refs(images, "square"), created, ag["name"])
        logo = upload_images(client, cid, plan_dir, image_refs(images, "logo"), created, ag["name"])
        aga_op, aga = _paused_ad(client, ag_rn, final_urls(rda, ag, camp))
        info = aga.ad.responsive_display_ad
        _append_texts(client, info.headlines, require_texts(texts(rda.get("headlines")), 1, 5, 30, f"{ag['name']} headlines"))
        info.long_headline.text = str(rda["long_headline"]).strip()
        _append_texts(client, info.descriptions, require_texts(texts(rda.get("descriptions")), 1, 5, 90, f"{ag['name']} descriptions"))
        info.business_name = str(rda["business_name"]).strip()
        if rda.get("call_to_action"):
            info.call_to_action_text = str(rda["call_to_action"]).strip()
        _append_images(client, info.marketing_images, marketing)
        _append_images(client, info.square_marketing_images, square)
        _append_images(client, info.logo_images, logo)
        _commit_ad(client, cid, aga_op, created)


def execute_shopping(client, cid: str, camp: dict, created: dict, plan_dir: Path, plan: dict | None = None) -> None:
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "SHOPPING", budget_rn, created)
    campaign.manual_cpc = client.get_type("ManualCpc")
    campaign.shopping_setting.merchant_id = int(digits_only(str(camp["merchant_id"])))
    campaign.shopping_setting.feed_label = str(camp["feed_label"]).strip()
    campaign.shopping_setting.campaign_priority = int(camp.get("campaign_priority") or 0)
    campaign.shopping_setting.enable_local = bool(camp.get("enable_local") or False)
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    agc_svc = client.get_service("AdGroupCriterionService")
    for ag in camp["ad_groups"]:
        cpc = ad_group_cpc_micros(ag, camp, plan)
        ag_rn = _ad_group(
            client, cid, ag["name"], camp_rn, created, "SHOPPING_PRODUCT_ADS", cpc_bid_micros=cpc
        )
        op = client.get_type("AdGroupCriterionOperation")
        criterion = op.create
        criterion.ad_group = ag_rn
        criterion.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
        criterion.listing_group.type_ = client.enums.ListingGroupTypeEnum.UNIT
        res = agc_svc.mutate_ad_group_criteria(customer_id=cid, operations=[op])
        created.setdefault("ad_group_criteria", []).append(res.results[0].resource_name)


def execute_video(client, cid: str, camp: dict, created: dict, plan_dir: Path) -> None:
    subtype = str(camp.get("subtype") or "VIDEO_ACTION").upper()
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "VIDEO", budget_rn, created)
    campaign.advertising_channel_sub_type = getattr(
        client.enums.AdvertisingChannelSubTypeEnum, subtype
    )
    if subtype == "VIDEO_NON_SKIPPABLE":
        campaign.target_cpm = client.get_type("TargetCpm")
    else:
        campaign.maximize_conversions = client.get_type("MaximizeConversions")
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    ag_type = "VIDEO_NON_SKIPPABLE_IN_STREAM" if subtype == "VIDEO_NON_SKIPPABLE" else "VIDEO_RESPONSIVE"
    cpm = int(camp["target_cpm_micros"]) if subtype == "VIDEO_NON_SKIPPABLE" else None
    fields = (
        "headlines",
        "long_headlines",
        "descriptions",
        "business_name",
        "final_urls",
        "youtube_video_ids",
        "call_to_action",
        "action_headline",
        "images",
    )
    for ag in camp["ad_groups"]:
        ag_rn = _ad_group(client, cid, ag["name"], camp_rn, created, ag_type, cpm_bid_micros=cpm)
        block = merged(ag, "video_ad", fields)
        videos = upload_videos(client, cid, block.get("youtube_video_ids") or [], created)
        urls = final_urls(block, ag, camp)
        if subtype == "VIDEO_NON_SKIPPABLE":
            for resource in videos:
                aga_op, aga = _paused_ad(client, ag_rn, urls)
                info = aga.ad.video_ad
                video = client.get_type("AdVideoAsset")
                video.asset = resource
                info.video = video
                info.non_skippable.action_headline = str(block["action_headline"]).strip()
                info.non_skippable.action_button_label = str(block["call_to_action"]).strip()
                _commit_ad(client, cid, aga_op, created)
            continue
        aga_op, aga = _paused_ad(client, ag_rn, urls)
        info = aga.ad.video_responsive_ad
        _append_texts(client, info.headlines, texts(block.get("headlines")))
        _append_texts(client, info.long_headlines, texts(block.get("long_headlines")))
        _append_texts(client, info.descriptions, texts(block.get("descriptions")))
        _append_texts(client, info.call_to_actions, [str(block["call_to_action"]).strip()])
        info.business_name.text = str(block["business_name"]).strip()
        for resource in videos:
            video = client.get_type("AdVideoAsset")
            video.asset = resource
            info.videos.append(video)
        logos = image_refs((block.get("images") or {}), "logo")
        if logos:
            _append_images(
                client,
                info.logo_images,
                upload_images(client, cid, plan_dir, logos, created, ag["name"]),
            )
        _commit_ad(client, cid, aga_op, created)


def execute_pmax(client, cid: str, camp: dict, created: dict, plan_dir: Path) -> None:
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "PERFORMANCE_MAX", budget_rn, created)
    campaign.brand_guidelines_enabled = False
    campaign.maximize_conversions = client.get_type("MaximizeConversions")
    if camp.get("positive_geo_target_type"):
        campaign.geo_target_type_setting.positive_geo_target_type = getattr(
            client.enums.PositiveGeoTargetTypeEnum, camp["positive_geo_target_type"]
        )
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    ag_svc = client.get_service("AssetGroupService")
    link_svc = client.get_service("AssetGroupAssetService")
    for group in _pmax_groups(camp):
        label = group.get("name") or camp["name"]
        business = str(group.get("business_name") or camp.get("business_name")).strip()
        images = group.get("images") or camp.get("images") or {}
        headlines = upload_texts(
            client, cid,
            require_texts(texts(group.get("headlines")), 3, 15, 30, f"{label} headlines"),
            created, f"{label} headline",
        )
        longs = upload_texts(
            client, cid,
            require_texts(texts(group.get("long_headlines")), 1, 5, 90, f"{label} long_headlines"),
            created, f"{label} long",
        )
        descriptions = upload_texts(
            client, cid,
            require_texts(texts(group.get("descriptions")), 2, 5, 90, f"{label} descriptions"),
            created, f"{label} desc",
        )
        names = upload_texts(client, cid, [business], created, f"{label} business")
        marketing = upload_images(client, cid, plan_dir, image_refs(images, "marketing"), created, label)
        square = upload_images(client, cid, plan_dir, image_refs(images, "square"), created, label)
        logo = upload_images(client, cid, plan_dir, image_refs(images, "logo"), created, label)
        op = client.get_type("AssetGroupOperation")
        asset_group = op.create
        asset_group.name = label
        asset_group.campaign = camp_rn
        asset_group.status = client.enums.AssetGroupStatusEnum.PAUSED
        for url in final_urls(group, camp):
            asset_group.final_urls.append(url)
        ag_rn = ag_svc.mutate_asset_groups(customer_id=cid, operations=[op]).results[0].resource_name
        created.setdefault("asset_groups", []).append(ag_rn)
        pairs = (
            (headlines, "HEADLINE"),
            (longs, "LONG_HEADLINE"),
            (descriptions, "DESCRIPTION"),
            (names, "BUSINESS_NAME"),
            (marketing, "MARKETING_IMAGE"),
            (square, "SQUARE_MARKETING_IMAGE"),
            (logo, "LOGO"),
        )
        link_ops = []
        for resources, field_type in pairs:
            for resource in resources:
                link = client.get_type("AssetGroupAssetOperation")
                row = link.create
                row.asset_group = ag_rn
                row.asset = resource
                row.field_type = getattr(client.enums.AssetFieldTypeEnum, field_type)
                link_ops.append(link)
        video_ids = group.get("youtube_video_ids") or camp.get("youtube_video_ids") or []
        if video_ids:
            videos = upload_videos(client, cid, video_ids, created)
            for resource in videos:
                link = client.get_type("AssetGroupAssetOperation")
                row = link.create
                row.asset_group = ag_rn
                row.asset = resource
                row.field_type = client.enums.AssetFieldTypeEnum.YOUTUBE_VIDEO
                link_ops.append(link)
        res = link_svc.mutate_asset_group_assets(customer_id=cid, operations=link_ops)
        created.setdefault("asset_group_assets", []).extend(r.resource_name for r in res.results)
        themes = [str(t).strip() for t in (group.get("search_themes") or camp.get("search_themes") or []) if str(t).strip()]
        if themes:
            signal_svc = client.get_service("AssetGroupSignalService")
            signal_ops = []
            for theme in themes[:50]:
                op = client.get_type("AssetGroupSignalOperation")
                signal = op.create
                signal.asset_group = ag_rn
                signal.search_theme.text = theme[:80]
                signal_ops.append(op)
            sig = signal_svc.mutate_asset_group_signals(customer_id=cid, operations=signal_ops)
            created.setdefault("asset_group_signals", []).extend(r.resource_name for r in sig.results)


def execute_dgen(client, cid: str, camp: dict, created: dict, plan_dir: Path) -> None:
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "DEMAND_GEN", budget_rn, created)
    campaign.maximize_conversions = client.get_type("MaximizeConversions")
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    fields = ("headlines", "descriptions", "business_name", "final_urls", "images", "call_to_action", "format", "long_headlines", "youtube_video_ids")
    for ag in camp["ad_groups"]:
        ag_rn = _ad_group(client, cid, ag["name"], camp_rn, created, None)
        block = merged(ag, "demand_gen", fields)
        fmt = str(block.get("format") or "multi_asset").lower()
        aga_op, aga = _paused_ad(client, ag_rn, final_urls(block, ag, camp))
        if fmt == "video":
            info = aga.ad.demand_gen_video_responsive_ad
            _append_texts(client, info.headlines, require_texts(texts(block.get("headlines")), 1, 5, 40, f"{ag['name']} headlines"))
            _append_texts(client, info.long_headlines, require_texts(texts(block.get("long_headlines") or ag.get("long_headlines")), 1, 5, 90, f"{ag['name']} long_headlines"))
            _append_texts(client, info.descriptions, require_texts(texts(block.get("descriptions")), 1, 5, 90, f"{ag['name']} descriptions"))
            info.business_name.text = str(block["business_name"]).strip()
            cta = client.get_type("AdCallToActionAsset")
            cta.asset = upload_cta(client, cid, str(block["call_to_action"]), created)
            info.call_to_actions.append(cta)
            for resource in upload_videos(client, cid, block.get("youtube_video_ids") or ag.get("youtube_video_ids") or [], created):
                video = client.get_type("AdVideoAsset")
                video.asset = resource
                info.videos.append(video)
        else:
            images = block.get("images") or {}
            info = aga.ad.demand_gen_multi_asset_ad
            _append_texts(client, info.headlines, require_texts(texts(block.get("headlines")), 1, 5, 40, f"{ag['name']} headlines"))
            _append_texts(client, info.descriptions, require_texts(texts(block.get("descriptions")), 1, 5, 90, f"{ag['name']} descriptions"))
            info.business_name = str(block["business_name"]).strip()
            if block.get("call_to_action"):
                info.call_to_action_text = str(block["call_to_action"]).strip()
            _append_images(
                client,
                info.marketing_images,
                upload_images(client, cid, plan_dir, image_refs(images, "marketing"), created, ag["name"]),
            )
            _append_images(
                client,
                info.square_marketing_images,
                upload_images(client, cid, plan_dir, image_refs(images, "square"), created, ag["name"]),
            )
            _append_images(
                client,
                info.logo_images,
                upload_images(client, cid, plan_dir, image_refs(images, "logo"), created, ag["name"]),
            )
        _commit_ad(client, cid, aga_op, created)


def execute_app(client, cid: str, camp: dict, created: dict, plan_dir: Path) -> None:
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "MULTI_CHANNEL", budget_rn, created)
    campaign.advertising_channel_sub_type = client.enums.AdvertisingChannelSubTypeEnum.APP_CAMPAIGN
    campaign.app_campaign_setting.app_id = str(camp["app_id"]).strip()
    campaign.app_campaign_setting.app_store = getattr(
        client.enums.AppCampaignAppStoreEnum, str(camp["app_store"]).upper()
    )
    goal = str(camp.get("bidding_strategy_goal_type") or "OPTIMIZE_INSTALLS_WITHOUT_TARGET_INSTALL_COST")
    campaign.app_campaign_setting.bidding_strategy_goal_type = getattr(
        client.enums.AppCampaignBiddingStrategyGoalTypeEnum, goal
    )
    if camp.get("target_cpa_micros") is not None:
        campaign.target_cpa.target_cpa_micros = int(camp["target_cpa_micros"])
    elif camp.get("target_cpa") is not None:
        campaign.target_cpa.target_cpa_micros = dollars_to_micros(camp["target_cpa"])
    elif camp.get("target_roas") is not None:
        campaign.target_roas.target_roas = float(camp["target_roas"])
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    for ag in camp["ad_groups"]:
        ag_rn = _ad_group(client, cid, ag["name"], camp_rn, created, None)
        block = merged(ag, "app_ad", ("headlines", "descriptions", "images", "youtube_video_ids"))
        aga_op = client.get_type("AdGroupAdOperation")
        aga = aga_op.create
        aga.ad_group = ag_rn
        aga.status = client.enums.AdGroupAdStatusEnum.PAUSED
        info = aga.ad.app_ad
        _append_texts(client, info.headlines, texts(block.get("headlines")))
        _append_texts(client, info.descriptions, texts(block.get("descriptions")))
        images = block.get("images") or {}
        refs = image_refs(images, "marketing") + image_refs(images, "square")
        if refs:
            _append_images(client, info.images, upload_images(client, cid, plan_dir, refs, created, ag["name"]))
        for resource in upload_videos(client, cid, block.get("youtube_video_ids") or [], created):
            video = client.get_type("AdVideoAsset")
            video.asset = resource
            info.youtube_videos.append(video)
        _commit_ad(client, cid, aga_op, created)


def execute_hotel(client, cid: str, camp: dict, created: dict, plan_dir: Path) -> None:
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "HOTEL", budget_rn, created)
    campaign.hotel_setting.hotel_center_id = int(digits_only(str(camp["hotel_center_id"])))
    campaign.percent_cpc.cpc_bid_ceiling_micros = int(camp["cpc_bid_ceiling_micros"])
    campaign.network_settings.target_google_search = True
    campaign.network_settings.target_search_network = False
    campaign.network_settings.target_content_network = False
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    for ag in camp["ad_groups"]:
        ag_svc = client.get_service("AdGroupService")
        ag_op = client.get_type("AdGroupOperation")
        group = ag_op.create
        group.name = ag["name"]
        group.campaign = camp_rn
        group.status = client.enums.AdGroupStatusEnum.PAUSED
        group.type_ = client.enums.AdGroupTypeEnum.HOTEL_ADS
        group.percent_cpc_bid_micros = int(ag["percent_cpc_bid_micros"])
        resource = ag_svc.mutate_ad_groups(customer_id=cid, operations=[ag_op]).results[0].resource_name
        created.setdefault("ad_groups", []).append(resource)


def execute_travel(client, cid: str, camp: dict, created: dict, plan_dir: Path) -> None:
    budget_rn = create_budget(client, cid, camp, created, shared=False)
    camp_svc, camp_op, campaign = _new_campaign(client, cid, camp, "TRAVEL", budget_rn, created)
    campaign.travel_campaign_settings.travel_account_id = int(digits_only(str(camp["travel_account_id"])))
    campaign.maximize_conversions = client.get_type("MaximizeConversions")
    camp_rn = _commit_campaign(camp_svc, cid, camp_op, created)
    add_criteria(client, cid, camp, camp_rn, created)
    for ag in camp["ad_groups"]:
        _ad_group(client, cid, ag["name"], camp_rn, created, "TRAVEL_ADS")
