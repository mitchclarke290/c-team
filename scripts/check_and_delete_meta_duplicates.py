#!/usr/bin/env python3
"""
Find and delete duplicate ads in each ad set across Meta accounts:
1. Eat Clean Bro (act_10100936830635952, Campaign 52517278312638)
2. Auto Image (act_2028558907792338, Campaign 120252031481280502)
3. Jenkinson's (act_265752591)
"""
import json
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS
from meta_api import act_digits, graph, load_token


def dedupe_campaign(act: str, camp_id: str, label: str, token: str) -> list[str]:
    print(f"\n=== Auditing {label} (Campaign {camp_id}) ===")
    ads = graph("GET", f"{camp_id}/ads?fields=id,name,status,adset_id,created_time&limit=150", token).get("data", [])
    print(f"Total ads found: {len(ads)}")

    by_adset = {}
    for a in ads:
        by_adset.setdefault(a["adset_id"], []).append(a)

    deleted_ids = []

    for as_id, ad_list in by_adset.items():
        seen = {}
        for a in ad_list:
            seen.setdefault(a["name"], []).append(a)

        for name, items in seen.items():
            if len(items) > 1:
                # Sort by created_time or ID, keep the first one, delete subsequent duplicates
                items_sorted = sorted(items, key=lambda x: x.get("created_time") or x["id"])
                keep = items_sorted[0]
                to_delete = items_sorted[1:]
                print(f"  [DUPES in AdSet {as_id}] '{name}' x{len(items)} -> Keeping {keep['id']}, deleting {[x['id'] for x in to_delete]}")
                for dupe in to_delete:
                    time.sleep(1)
                    try:
                        graph("DELETE", dupe["id"], token)
                        deleted_ids.append(dupe["id"])
                        print(f"    -> Deleted duplicate ad {dupe['id']}")
                    except Exception as e:
                        print(f"    -> Error deleting {dupe['id']}: {e}")

    return deleted_ids


def main():
    token = load_token()
    all_deleted = {}

    # 1. Eat Clean Bro
    ecb_act = act_digits("act_10100936830635952")
    ecb_camp = "52517278312638"
    all_deleted["ecb"] = dedupe_campaign(ecb_act, ecb_camp, "Eat Clean Bro", token)

    # 2. Auto Image Egg Harbor
    ai_act = act_digits("act_2028558907792338")
    ai_camp = "120252031481280502"
    all_deleted["auto_image_eh"] = dedupe_campaign(ai_act, ai_camp, "Auto Image Egg Harbor", token)

    # 3. Jenkinson's
    jenk_act = act_digits("act_265752591")
    # Check recent campaigns
    camps = graph("GET", f"act_{jenk_act}/campaigns?fields=id,name,status&limit=5", token).get("data", [])
    for c in camps:
        if "open all year" in c["name"].lower():
            all_deleted["jenk"] = dedupe_campaign(jenk_act, c["id"], f"Jenkinson's ({c['name']})", token)

    print("\n=== SUMMARY OF DELETED DUPLICATES ===")
    total = sum(len(v) for v in all_deleted.values())
    print(f"Total duplicate ads deleted: {total}")
    for k, ids in all_deleted.items():
        print(f"  {k}: {len(ids)} deleted -> {ids}")

    run_log = RUNS / f"{date.today().isoformat()}-meta-duplicates-cleanup.md"
    run_log.write_text(
        f"# {date.today().isoformat()} Meta Duplicate Ads Cleanup\n\n"
        f"- Total duplicate ads deleted: {total}\n"
        f"- Breakdown:\n"
        f"```json\n{json.dumps(all_deleted, indent=2)}\n```\n"
    )
    print(f"WROTE {run_log}")


if __name__ == "__main__":
    main()
