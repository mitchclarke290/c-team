#!/usr/bin/env python3
"""
Correct attributes of already-published Meta campaigns, ad sets, and ads.

Handles both:
1. In-place mutable updates (name, status, daily_budget, end_time, targeting tweaks).
2. Duplication Pattern for IMMUTABLE fields:
   When an attribute cannot be changed post-publish (e.g. optimization_goal,
   billing_event, destination_type, promoted_object, campaign objective),
   this script:
   - Fetches the original object and its full configuration
   - Creates a new duplicated object with the corrected attribute
   - Clones all child ads/creatives to the new object
   - Deletes (or archives) the original object

Usage:
  # Check / preview what is mutable vs immutable:
  ./correct_meta_asset.py --adset-id <id> --set optimization_goal=LANDING_PAGE_VIEWS --dry-run

  # Execute ad set correction with duplication pattern:
  ./correct_meta_asset.py --adset-id <id> --set optimization_goal=LANDING_PAGE_VIEWS --confirm
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gads_client import RUNS
from meta_api import graph, load_token

IMMUTABLE_CAMPAIGN_FIELDS = {
    "objective",
    "buying_type",
    "special_ad_categories",
    "is_skadnetwork_attribution",
}

IMMUTABLE_ADSET_FIELDS = {
    "optimization_goal",
    "billing_event",
    "destination_type",
    "promoted_object",
    "is_dynamic_creative",
    "attribution_spec",
    "frequency_control_specs",
}

IMMUTABLE_CREATIVE_FIELDS = {
    "primary_text",
    "headline",
    "description",
    "link",
    "image_hash",
    "image_url",
    "video_id",
    "cta",
    "call_to_action",
}


def parse_updates(raw_pairs: list[str]) -> dict:
    updates = {}
    for pair in raw_pairs:
        if "=" not in pair:
            sys.exit(f"Invalid format for --set '{pair}'. Expected key=value")
        key, val = pair.split("=", 1)
        key = key.strip()
        val = val.strip()
        # Parse numbers / booleans / json if applicable
        if val.lower() == "true":
            parsed = True
        elif val.lower() == "false":
            parsed = False
        elif val.isdigit():
            parsed = int(val)
        elif val.startswith("{") or val.startswith("["):
            try:
                parsed = json.loads(val)
            except Exception:
                parsed = val
        else:
            parsed = val
        updates[key] = parsed
    return updates


def correct_adset(
    adset_id: str,
    updates: dict,
    token: str,
    confirm: bool,
    delete_original: bool = True,
) -> dict:
    # 1. Fetch existing ad set
    fields = (
        "id,name,campaign_id,account_id,status,daily_budget,lifetime_budget,"
        "billing_event,optimization_goal,destination_type,targeting,promoted_object,"
        "bid_strategy,bid_amount,start_time,end_time"
    )
    original = graph("GET", f"{adset_id}?fields={fields}", token)
    if not original or not original.get("id"):
        sys.exit(f"Ad set {adset_id} not found")

    act = f"act_{original['account_id']}"
    campaign_id = original["campaign_id"]

    has_immutable = any(k in IMMUTABLE_ADSET_FIELDS for k in updates)
    print(f"Ad Set {adset_id} ('{original.get('name')}')")
    print(f"Requested updates: {json.dumps(updates, indent=2)}")
    print(f"Contains immutable fields requiring duplication pattern: {has_immutable}")

    if not has_immutable:
        # In-place update
        if not confirm:
            print("[DRY_RUN] Would execute in-place POST update:")
            print(json.dumps(updates, indent=2))
            return {"mode": "in_place", "dry_run": True, "updates": updates}

        res = graph("POST", adset_id, token, updates)
        print(f"In-place update successful: {res}")
        return {"mode": "in_place", "id": adset_id, "success": True}

    # Duplication pattern
    # Build payload for new ad set
    payload = {
        "name": updates.get("name") or original.get("name"),
        "campaign_id": updates.get("campaign_id") or campaign_id,
        "status": updates.get("status") or original.get("status") or "PAUSED",
        "billing_event": updates.get("billing_event") or original.get("billing_event") or "IMPRESSIONS",
        "optimization_goal": updates.get("optimization_goal") or original.get("optimization_goal"),
        "targeting": updates.get("targeting") or original.get("targeting"),
    }
    if original.get("destination_type") or updates.get("destination_type"):
        payload["destination_type"] = updates.get("destination_type") or original.get("destination_type")
    if original.get("daily_budget") or updates.get("daily_budget"):
        payload["daily_budget"] = updates.get("daily_budget") or original.get("daily_budget")
    if original.get("bid_strategy") or updates.get("bid_strategy"):
        payload["bid_strategy"] = updates.get("bid_strategy") or original.get("bid_strategy")
    if original.get("promoted_object") or updates.get("promoted_object"):
        payload["promoted_object"] = updates.get("promoted_object") or original.get("promoted_object")
    if original.get("start_time") or updates.get("start_time"):
        payload["start_time"] = updates.get("start_time") or original.get("start_time")
    if original.get("end_time") or updates.get("end_time"):
        payload["end_time"] = updates.get("end_time") or original.get("end_time")

    # Fetch child ads
    ads_res = graph("GET", f"{adset_id}/ads?fields=id,name,status,creative{{id}}", token)
    child_ads = ads_res.get("data", [])

    print(f"\nFound {len(child_ads)} child ads to clone:")
    for ad in child_ads:
        print(f" - Ad {ad['id']}: '{ad.get('name')}' (Creative: {ad.get('creative', {}).get('id')})")

    if not confirm:
        print("\n[DRY_RUN] Would create replacement ad set with payload:")
        print(json.dumps(payload, indent=2))
        print(f"[DRY_RUN] Would re-create {len(child_ads)} ads under new ad set")
        if delete_original:
            print(f"[DRY_RUN] Would delete original ad set {adset_id}")
        return {"mode": "duplicate", "dry_run": True, "payload": payload, "child_ads": len(child_ads)}

    # Create new ad set
    new_adset = graph("POST", f"{act}/adsets", token, payload)
    new_adset_id = new_adset["id"]
    print(f"Created new replacement ad set: {new_adset_id}")

    created_ads = []
    for ad in child_ads:
        ad_payload = {
            "name": ad["name"],
            "adset_id": new_adset_id,
            "status": ad.get("status") or "PAUSED",
            "creative": {"creative_id": ad["creative"]["id"]},
        }
        new_ad = graph("POST", f"{act}/ads", token, ad_payload)
        created_ads.append(new_ad["id"])
        print(f" - Cloned ad '{ad['name']}' -> {new_ad['id']}")

    if delete_original:
        del_res = graph("DELETE", adset_id, token)
        print(f"Deleted original ad set {adset_id}: {del_res}")

    result = {
        "mode": "duplicate_and_delete" if delete_original else "duplicate",
        "original_adset_id": adset_id,
        "new_adset_id": new_adset_id,
        "created_ads": created_ads,
        "deleted_original": delete_original,
    }
    _write_run_log("adset-correction", result)
    return result


def _write_run_log(tag: str, details: dict) -> None:
    today = date.today().isoformat()
    log_path = RUNS / f"{today}-meta-{tag}.md"
    content = [
        f"# {today} Meta Asset Correction",
        "",
        "```json",
        json.dumps(details, indent=2),
        "```",
        "",
    ]
    log_path.write_text("\n".join(content))


def main() -> int:
    parser = argparse.ArgumentParser(description="Correct mutable or immutable Meta assets")
    parser.add_argument("--adset-id", help="Ad Set ID to correct")
    parser.add_argument("--campaign-id", help="Campaign ID to correct")
    parser.add_argument(
        "--set",
        action="append",
        default=[],
        help="Attribute to set in key=value format (can specify multiple)",
    )
    parser.add_argument("--confirm", action="store_true", help="Execute changes (default is dry-run)")
    parser.add_argument("--keep-original", action="store_true", help="Do not delete original object after duplication")
    args = parser.parse_args()

    if not args.set:
        sys.exit("Please specify at least one --set key=value")

    token = load_token()
    updates = parse_updates(args.set)

    if args.adset_id:
        correct_adset(
            args.adset_id,
            updates,
            token,
            confirm=args.confirm,
            delete_original=not args.keep_original,
        )
        return 0

    if args.campaign_id:
        sys.exit("Campaign-level correction is not yet needed; use --adset-id for ad set corrections.")

    sys.exit("Please provide --adset-id")


if __name__ == "__main__":
    raise SystemExit(main())
