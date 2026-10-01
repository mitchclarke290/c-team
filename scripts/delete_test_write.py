#!/usr/bin/env python3
"""Remove resources created by a confirmed test-stage execute. Test CID only."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from google.ads.googleads.errors import GoogleAdsException

from gads_client import TEST_CUSTOMER_ID, build_client, digits_only


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--receipt", required=True, help="launches/<slug>/test_result.json")
    p.add_argument("--confirm", action="store_true")
    args = p.parse_args()
    receipt = json.loads(Path(args.receipt).read_text())
    if receipt.get("stage") != "test":
        sys.exit("refusing: receipt stage is not test")
    cid = digits_only(str(receipt.get("customer_id") or ""))
    login = digits_only(str(receipt.get("login_customer_id") or ""))
    if cid != TEST_CUSTOMER_ID:
        sys.exit(f"refusing: delete is test-CID only ({TEST_CUSTOMER_ID}), receipt has {cid}")
    created = receipt.get("created") or {}
    campaigns = created.get("campaigns") or []
    print(f"login={login} customer={cid} campaigns_to_remove={len(campaigns)}")
    for rn in campaigns:
        print(" ", rn)
    if not campaigns:
        sys.exit("no campaigns in receipt")
    if not args.confirm:
        print("DRY_RUN — pass --confirm after QA approval to remove test campaigns")
        return 0
    client = build_client(login)
    svc = client.get_service("CampaignService")
    ops = []
    for rn in campaigns:
        op = client.get_type("CampaignOperation")
        op.remove = rn
        ops.append(op)
    try:
        res = svc.mutate_campaigns(customer_id=cid, operations=ops)
    except GoogleAdsException as ex:
        print("GoogleAdsException")
        for e in ex.failure.errors:
            print(" -", e.message)
        return 1
    print(f"REMOVED {len(res.results)}")
    receipt["deleted"] = True
    Path(args.receipt).write_text(json.dumps(receipt, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
