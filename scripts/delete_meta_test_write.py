#!/usr/bin/env python3
"""Delete Meta campaigns listed on a test-stage receipt. Testing ad account only."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from meta_api import act_digits, graph, load_token


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--receipt", required=True, help="launches/<slug>/meta_test_result.json")
    p.add_argument("--confirm", action="store_true")
    args = p.parse_args()
    receipt = json.loads(Path(args.receipt).read_text())
    if receipt.get("platform") != "meta" or receipt.get("stage") != "test":
        sys.exit("refusing: receipt is not a meta test write")
    act = act_digits(str(receipt.get("ad_account_id") or ""))
    campaigns = (receipt.get("created") or {}).get("campaigns") or []
    print(f"ad_account=act_{act} campaigns_to_remove={len(campaigns)}")
    for campaign_id in campaigns:
        print(" ", campaign_id)
    if not campaigns:
        sys.exit("no campaigns in receipt")
    if receipt.get("deleted"):
        sys.exit("receipt is already marked deleted")
    if not args.confirm:
        print("DRY_RUN — pass --confirm after QA approval to remove the test campaigns")
        return 0
    token = load_token()
    removed = []
    for campaign_id in campaigns:
        info = graph("GET", f"{campaign_id}?fields=account_id", token)
        owner = act_digits(str(info.get("account_id") or ""))
        if owner != act:
            sys.exit(f"refusing: campaign {campaign_id} is in act_{owner or '?'}, receipt is act_{act}")
        graph("DELETE", str(campaign_id), token)
        removed.append(campaign_id)
        print("REMOVED", campaign_id)
    receipt["deleted"] = True
    receipt["removed"] = removed
    Path(args.receipt).write_text(json.dumps(receipt, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
