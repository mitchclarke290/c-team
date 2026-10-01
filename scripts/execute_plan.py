#!/usr/bin/env python3
"""
Create Google Ads objects from launches/<slug>/plan.json.

Dry-run unless --confirm.
--stage test  → always TEST_CUSTOMER_ID (3077854578); refuses any other CID.
--stage client → plan accounts.google_ads.customer_id; refuses the test CID.

Writes search, display, shopping, video, pmax, demand gen, app, hotel, and travel.
Smart, local, and local services are refused. Everything created PAUSED.
Does not invent geo IDs, keywords, copy, bids, or image files.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from google.ads.googleads.errors import GoogleAdsException

from gads_campaigns import default_cpc_micros, summary_lines, validate_campaign
from gads_campaigns import execute as execute_campaign
from gads_client import (
    LAUNCHES,
    RUNS,
    TEST_CUSTOMER_ID,
    build_client,
    digits_only,
)


def load_plan(path: Path) -> dict:
    plan = json.loads(path.read_text())
    if not isinstance(plan, dict):
        sys.exit("plan.json must be an object")
    return plan


def resolve_ids(plan: dict, stage: str) -> tuple[str, str]:
    gads = (plan.get("accounts") or {}).get("google_ads") or {}
    login = digits_only(str(gads.get("login_customer_id") or ""))
    if len(login) != 10:
        sys.exit("plan.accounts.google_ads.login_customer_id is required (10 digits)")
    if stage == "test":
        return login, TEST_CUSTOMER_ID
    cid = digits_only(str(gads.get("customer_id") or ""))
    if len(cid) != 10:
        sys.exit("client stage requires plan.accounts.google_ads.customer_id (10 digits)")
    if cid == TEST_CUSTOMER_ID:
        sys.exit("client stage refuses the testing CID; paste the live client customer ID")
    return login, cid


def google_campaigns(plan: dict) -> list[dict]:
    return [
        c
        for c in (plan.get("campaigns") or [])
        if str(c.get("platform") or "google_ads") == "google_ads"
    ]


def echo_plan(plan: dict, stage: str, login: str, cid: str) -> None:
    print(f"stage={stage}")
    print(f"login_customer_id={login}")
    print(f"customer_id={cid}")
    print(f"default_cpc_micros={default_cpc_micros({}, plan)}")
    print("status=PAUSED")
    for camp in google_campaigns(plan):
        for line in summary_lines(camp):
            print(line)


def write_receipt(slug: str, stage: str, login: str, cid: str, created: dict, confirmed: bool, plan: dict) -> Path:
    out_name = "test_result.json" if stage == "test" else "result.json"
    dest = LAUNCHES / slug / out_name
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "slug": slug,
        "stage": stage,
        "confirmed": confirmed,
        "login_customer_id": login,
        "customer_id": cid,
        "default_cpc_micros": default_cpc_micros({}, plan),
        "created": created,
        "date": date.today().isoformat(),
    }
    dest.write_text(json.dumps(payload, indent=2) + "\n")
    run = RUNS / f"{date.today().isoformat()}-{slug}-{stage}.md"
    lines = [
        f"# {date.today().isoformat()} {slug} ({stage})",
        "",
        f"- MCC: `{login}`",
        f"- customer_id: `{cid}`",
        f"- default_cpc_micros: `{default_cpc_micros({}, plan)}`",
        f"- confirmed: {confirmed}",
        f"- paused: true",
        "",
        "## Resource names",
        "",
        "```json",
        json.dumps(created, indent=2),
        "```",
        "",
    ]
    run.write_text("\n".join(lines))
    return dest


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--plan", required=True, help="Path to plan.json")
    p.add_argument("--slug", help="Launch slug (default: plan parent folder name)")
    p.add_argument("--stage", choices=["test", "client"], default="test")
    p.add_argument("--confirm", action="store_true", help="Actually mutate. Default is dry-run.")
    args = p.parse_args()
    plan_path = Path(args.plan).resolve()
    plan = load_plan(plan_path)
    slug = args.slug or plan.get("slug") or plan_path.parent.name
    login, cid = resolve_ids(plan, args.stage)
    campaigns = google_campaigns(plan)
    if not campaigns:
        sys.exit("no google_ads campaigns in plan")
    for camp in campaigns:
        validate_campaign(camp, plan_path.parent, plan)
    echo_plan(plan, args.stage, login, cid)
    if not args.confirm:
        print("DRY_RUN — pass --confirm after Slack gates to mutate")
        write_receipt(slug, args.stage, login, cid, {"dry_run": True, "campaigns": []}, False, plan)
        return 0

    client = build_client(login)
    created: dict = {}
    try:
        for camp in campaigns:
            execute_campaign(client, cid, camp, created, plan_path.parent, plan)
    except GoogleAdsException as ex:
        print("GoogleAdsException")
        for e in ex.failure.errors:
            print(" -", e.message)
        return 1
    dest = write_receipt(slug, args.stage, login, cid, created, True, plan)
    print(f"WROTE {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
