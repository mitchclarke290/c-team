#!/usr/bin/env python3
"""
Create paused Meta campaigns from launches/<slug>/plan.json.

Dry-run unless --confirm. --confirm requires META_ACCESS_TOKEN.
--stage test uses accounts.meta.testing_ad_account_id (no default account).
--stage client uses accounts.meta.ad_account_id and refuses the testing account.

Types: awareness, traffic, engagement, leads, app, sales.
Copy, geo, pixel event, bids, and images come from the plan. Nothing is invented.
Spreadsheet import remains scripts/fill_meta_ads_manager_import.py.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gads_client import LAUNCHES, RUNS
from meta_api import CTA_KEYS, GENDER_IDS, META_TYPES, act_digits, die, graph, load_token, meta_type


def load_plan(path: Path) -> dict:
    plan = json.loads(path.read_text())
    if not isinstance(plan, dict):
        die("plan.json must be an object")
    return plan


def meta_accounts(plan: dict) -> dict:
    return (plan.get("accounts") or {}).get("meta") or {}


def resolve_act(plan: dict, stage: str) -> str:
    meta = meta_accounts(plan)
    test_id = act_digits(str(meta.get("testing_ad_account_id") or ""))
    client_id = act_digits(str(meta.get("ad_account_id") or ""))
    if stage == "test":
        if len(test_id) < 5:
            die(
                "test stage needs accounts.meta.testing_ad_account_id. "
                "There is no default Meta test account."
            )
        return test_id
    if len(client_id) < 5:
        die("client stage needs accounts.meta.ad_account_id")
    if test_id and client_id == test_id:
        die("client stage refuses the testing ad account")
    return client_id


def meta_campaigns(plan: dict) -> list[dict]:
    return [c for c in (plan.get("campaigns") or []) if str(c.get("platform") or "") == "meta"]


def cents(obj: dict) -> int | None:
    if obj.get("daily_budget_cents") is not None:
        return int(obj["daily_budget_cents"])
    if obj.get("daily_budget") is None:
        return None
    return int(round(float(obj["daily_budget"]) * 100))


def resolve_path(plan_dir: Path, ref: str) -> Path:
    path = Path(ref)
    if not path.is_absolute():
        path = plan_dir / ref
    if not path.is_file():
        die(f"image not found: {ref}")
    if path.stat().st_size <= 0 or path.stat().st_size > 8_000_000:
        die(f"image empty or over 8MB: {ref}")
    return path


def cta_of(value: str) -> str:
    key = str(value or "").upper().replace(" ", "_").replace("-", "_")
    if key not in CTA_KEYS:
        die(f"cta {value!r} is not a Meta call to action")
    return key


def special_categories(camp: dict) -> list[str]:
    raw = camp.get("special_ad_categories")
    if raw in (None, "", "NONE", ["NONE"]):
        return []
    if isinstance(raw, str):
        raw = [raw]
    allowed = {"HOUSING", "EMPLOYMENT", "CREDIT", "ISSUES_ELECTIONS_POLITICS", "FINANCIAL_PRODUCTS_SERVICES"}
    out = []
    for item in raw:
        key = str(item).upper()
        if key in ("", "NONE"):
            continue
        if key not in allowed:
            die(f"special_ad_category {item!r} is not a Meta category")
        out.append(key)
    return out


def genders_of(ad_set: dict) -> list[int] | None:
    raw = ad_set.get("genders")
    if not raw:
        return None
    ids = []
    for item in raw:
        if isinstance(item, int) and item in (1, 2):
            ids.append(item)
            continue
        label = str(item).lower()
        if label in ("all", "all genders"):
            return None
        if label not in GENDER_IDS:
            die(f"gender {item!r} must be male or female")
        ids.append(GENDER_IDS[label])
    return ids or None


def validate_campaign(camp: dict, plan: dict, plan_dir: Path) -> None:
    ctype = meta_type(camp)
    if ctype not in META_TYPES:
        die(f"meta type {ctype!r} is not writable. Use: {', '.join(sorted(META_TYPES))}")
    if not camp.get("name"):
        die("meta campaign name is required")
    if plan.get("default_cpc") is None and plan.get("default_cpc_micros") is None:
        gads = ((plan.get("accounts") or {}).get("google_ads") or {})
        if gads.get("default_cpc") is None and gads.get("default_cpc_micros") is None:
            die("default_cpc is required. Ask Mitchell — do not assume $1.")
    spec = META_TYPES[ctype]
    meta = meta_accounts(plan)
    if spec["promoted"] == "pixel":
        pixel = camp.get("pixel_id") or meta.get("pixel_id")
        event = camp.get("custom_event_type")
        if not pixel or not event:
            die(f"{camp['name']!r} needs pixel_id and custom_event_type from the brief")
    if spec["promoted"] == "app":
        if not (camp.get("application_id") and camp.get("object_store_url")):
            die(f"{camp['name']!r} needs application_id and object_store_url")
    page = meta.get("page_id") or camp.get("page_id")
    if not page:
        die("accounts.meta.page_id is required")
    ad_sets = camp.get("ad_sets") or []
    if not ad_sets:
        die(f"{camp['name']!r} has no ad_sets")
    campaign_budget = cents(camp)
    set_budgets = []
    for ad_set in ad_sets:
        if not ad_set.get("name"):
            die("ad set name is required")
        countries = ad_set.get("countries") or []
        circles = ad_set.get("custom_locations") or []
        if not countries and not circles:
            die(f"ad set {ad_set['name']!r} needs countries or custom_locations — will not default to US")
        if ad_set.get("interest_labels") or ad_set.get("interests"):
            if not ad_set.get("interest_ids"):
                die(f"ad set {ad_set['name']!r} has interest labels without interest_ids")
        genders_of(ad_set)
        set_budgets.append(cents(ad_set))
        ads = ad_set.get("ads") or []
        if not ads:
            die(f"ad set {ad_set['name']!r} needs ads[] with paired copy. Combinations are not invented.")
        for ad in ads:
            if not ad.get("name"):
                die("ad name is required")
            if not str(ad.get("primary_text") or "").strip():
                die(f"ad {ad.get('name')!r} needs primary_text")
            if not str(ad.get("headline") or "").strip():
                die(f"ad {ad.get('name')!r} needs headline")
            if len(str(ad.get("headline"))) > 255:
                die(f"ad {ad['name']!r} headline is over 255 characters")
            if not str(ad.get("link") or "").strip():
                die(f"ad {ad.get('name')!r} needs link")
            cta_of(str(ad.get("cta") or ""))
            if not ad.get("image_hash") and not ad.get("image_path"):
                die(f"ad {ad.get('name')!r} needs image_path or image_hash")
            if ad.get("image_path"):
                resolve_path(plan_dir, str(ad["image_path"]))
    if campaign_budget is None and any(v is None for v in set_budgets):
        die(f"{camp['name']!r} needs a campaign daily_budget or a daily_budget on every ad set")
    if campaign_budget is not None and any(v is not None for v in set_budgets):
        die(f"{camp['name']!r} has both a campaign budget and an ad set budget")


def targeting_of(ad_set: dict) -> dict:
    geo_locations: dict = {}
    if ad_set.get("countries"):
        geo_locations["countries"] = [str(c).upper() for c in ad_set["countries"]]
    if ad_set.get("custom_locations"):
        geo_locations["custom_locations"] = [
            {
                "latitude": float(row["lat"]),
                "longitude": float(row["lon"]),
                "radius": float(row["radius_miles"]),
                "distance_unit": "mile",
            }
            for row in ad_set["custom_locations"]
        ]
    targeting: dict = {
        "geo_locations": geo_locations,
        "targeting_automation": {"advantage_audience": 0},
    }
    if ad_set.get("age_min") is not None:
        targeting["age_min"] = int(ad_set["age_min"])
    if ad_set.get("age_max") is not None:
        targeting["age_max"] = int(ad_set["age_max"])
    genders = genders_of(ad_set)
    if genders:
        targeting["genders"] = genders
    if ad_set.get("interest_ids"):
        targeting["flexible_spec"] = [
            {"interests": [{"id": str(i)} for i in ad_set["interest_ids"]]}
        ]
    if ad_set.get("custom_audiences"):
        targeting["custom_audiences"] = [
            {"id": str(a["id"] if isinstance(a, dict) else a)}
            for a in ad_set["custom_audiences"]
        ]
    return targeting


def promoted_object(camp: dict, plan: dict, spec: dict) -> dict | None:
    kind = spec["promoted"]
    meta = meta_accounts(plan)
    if kind == "pixel":
        return {
            "pixel_id": str(camp.get("pixel_id") or meta.get("pixel_id")),
            "custom_event_type": str(camp["custom_event_type"]),
        }
    if kind == "app":
        return {
            "application_id": str(camp["application_id"]),
            "object_store_url": str(camp["object_store_url"]),
        }
    if kind == "page":
        return {"page_id": str(meta.get("page_id") or camp.get("page_id"))}
    return None


def campaign_body(camp: dict, use_campaign_budget: bool) -> dict:
    spec = META_TYPES[meta_type(camp)]
    body = {
        "name": camp["name"],
        "objective": spec["objective"],
        "status": "PAUSED",
        "special_ad_categories": special_categories(camp),
        "buying_type": "AUCTION",
        "is_adset_budget_sharing_enabled": False,
    }
    if use_campaign_budget:
        body["daily_budget"] = cents(camp)
        body["bid_strategy"] = "LOWEST_COST_WITHOUT_CAP"
    return body


def ad_set_body(camp: dict, ad_set: dict, plan: dict, campaign_id: str, use_campaign_budget: bool) -> dict:
    spec = META_TYPES[meta_type(camp)]
    body = {
        "name": ad_set["name"],
        "campaign_id": campaign_id,
        "status": "PAUSED",
        "billing_event": ad_set.get("billing_event") or "IMPRESSIONS",
        "optimization_goal": ad_set.get("optimization_goal") or spec["optimization_goal"],
        "targeting": targeting_of(ad_set),
    }
    destination = ad_set.get("destination_type") or spec["destination_type"]
    if destination:
        body["destination_type"] = destination
    promoted = promoted_object(camp, plan, spec)
    if promoted:
        body["promoted_object"] = promoted
    if not use_campaign_budget:
        body["daily_budget"] = cents(ad_set)
        body["bid_strategy"] = ad_set.get("bid_strategy") or "LOWEST_COST_WITHOUT_CAP"
    if ad_set.get("start_time"):
        body["start_time"] = ad_set["start_time"]
    if ad_set.get("end_time"):
        body["end_time"] = ad_set["end_time"]
    return body


def creative_body(ad: dict, page_id: str, image_hash: str, instagram_user_id: str | None) -> dict:
    link = str(ad["link"]).strip()
    link_data = {
        "link": link,
        "message": str(ad["primary_text"]).strip(),
        "name": str(ad["headline"]).strip(),
        "image_hash": image_hash,
        "call_to_action": {"type": cta_of(str(ad.get("cta") or "")), "value": {"link": link}},
    }
    if ad.get("description"):
        link_data["description"] = str(ad["description"]).strip()
    story = {"page_id": str(page_id), "link_data": link_data}
    if instagram_user_id:
        story["instagram_user_id"] = str(instagram_user_id)
    return {"name": ad["name"], "object_story_spec": story}


def echo(stage: str, act: str, plan: dict, plan_dir: Path) -> None:
    print(f"stage={stage}")
    print(f"ad_account=act_{act}")
    print(f"default_cpc={plan.get('default_cpc')}")
    print("status=PAUSED")
    for camp in meta_campaigns(plan):
        use_cbo = cents(camp) is not None
        print(f"  campaign type={meta_type(camp)} name={camp['name']!r} cbo={use_cbo}")
        print(json.dumps(campaign_body(camp, use_cbo), indent=2))
        for ad_set in camp["ad_sets"]:
            print(json.dumps(ad_set_body(camp, ad_set, plan, "<campaign_id>", use_cbo), indent=2))
            for ad in ad_set["ads"]:
                image_hash = ad.get("image_hash") or f"<upload {ad.get('image_path')}>"
                page = meta_accounts(plan).get("page_id") or camp.get("page_id")
                ig = meta_accounts(plan).get("instagram_user_id")
                print(json.dumps(creative_body(ad, page, image_hash, ig), indent=2))


def upload_image(act: str, token: str, plan_dir: Path, ad: dict) -> str:
    if ad.get("image_hash"):
        return str(ad["image_hash"])
    path = resolve_path(plan_dir, str(ad["image_path"]))
    payload = {"bytes": base64.b64encode(path.read_bytes()).decode()}
    result = graph("POST", f"act_{act}/adimages", token, payload)
    images = result.get("images") or {}
    for row in images.values():
        if isinstance(row, dict) and row.get("hash"):
            return row["hash"]
    die(f"Meta image upload returned no hash: {result}")


def execute(plan: dict, plan_dir: Path, act: str, token: str, created: dict) -> None:
    meta = meta_accounts(plan)
    page = meta.get("page_id")
    ig = meta.get("instagram_user_id")
    for camp in meta_campaigns(plan):
        use_cbo = cents(camp) is not None
        camp_res = graph("POST", f"act_{act}/campaigns", token, campaign_body(camp, use_cbo))
        camp_id = camp_res["id"]
        created.setdefault("campaigns", []).append(camp_id)
        for ad_set in camp["ad_sets"]:
            set_res = graph(
                "POST",
                f"act_{act}/adsets",
                token,
                ad_set_body(camp, ad_set, plan, camp_id, use_cbo),
            )
            set_id = set_res["id"]
            created.setdefault("adsets", []).append(set_id)
            for ad in ad_set["ads"]:
                image_hash = upload_image(act, token, plan_dir, ad)
                created.setdefault("image_hashes", []).append(image_hash)
                creative = graph(
                    "POST",
                    f"act_{act}/adcreatives",
                    token,
                    creative_body(ad, page or camp.get("page_id"), image_hash, ig),
                )
                created.setdefault("creatives", []).append(creative["id"])
                ad_res = graph(
                    "POST",
                    f"act_{act}/ads",
                    token,
                    {
                        "name": ad["name"],
                        "adset_id": set_id,
                        "creative": {"creative_id": creative["id"]},
                        "status": "PAUSED",
                    },
                )
                created.setdefault("ads", []).append(ad_res["id"])


def write_receipt(slug: str, stage: str, act: str, created: dict, confirmed: bool) -> Path:
    out_name = "meta_test_result.json" if stage == "test" else "meta_result.json"
    dest = LAUNCHES / slug / out_name
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "slug": slug,
        "platform": "meta",
        "stage": stage,
        "confirmed": confirmed,
        "ad_account_id": act,
        "created": created,
        "date": date.today().isoformat(),
    }
    dest.write_text(json.dumps(payload, indent=2) + "\n")
    run = RUNS / f"{date.today().isoformat()}-{slug}-meta-{stage}.md"
    run.write_text(
        "\n".join(
            [
                f"# {date.today().isoformat()} {slug} meta ({stage})",
                "",
                f"- ad account: `act_{act}`",
                f"- confirmed: {confirmed}",
                "- paused: true",
                "",
                "```json",
                json.dumps(created, indent=2),
                "```",
                "",
            ]
        )
    )
    return dest


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--plan", required=True)
    p.add_argument("--slug")
    p.add_argument("--stage", choices=["test", "client"], default="test")
    p.add_argument("--confirm", action="store_true")
    args = p.parse_args()
    plan_path = Path(args.plan).resolve()
    plan = load_plan(plan_path)
    slug = args.slug or plan.get("slug") or plan_path.parent.name
    campaigns = meta_campaigns(plan)
    if not campaigns:
        die("no meta campaigns in plan")
    for camp in campaigns:
        validate_campaign(camp, plan, plan_path.parent)
    act = resolve_act(plan, args.stage)
    echo(args.stage, act, plan, plan_path.parent)
    if not args.confirm:
        print("DRY_RUN — pass --confirm after Slack gates to mutate")
        write_receipt(slug, args.stage, act, {"dry_run": True, "campaigns": []}, False)
        return 0
    token = load_token()
    created: dict = {}
    execute(plan, plan_path.parent, act, token, created)
    dest = write_receipt(slug, args.stage, act, created, True)
    print(f"WROTE {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
