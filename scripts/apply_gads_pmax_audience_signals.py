#!/usr/bin/env python3
"""
Apply Audience Signals to all 5 Google PMax Asset Groups in Auto Image- East (3442012546):
Audience: MT remote starter (customers/3442012546/audiences/94755052)
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import RUNS, build_client

LOGIN_MCC = "5671434588"
CID = "3442012546"
AUDIENCE_RN = f"customers/{CID}/audiences/94755052"

ASSET_GROUPS = [
    ("East Brunswick", f"customers/{CID}/assetGroups/6768556064"),
    ("Egg Harbor City", f"customers/{CID}/assetGroups/6768520669"),
    ("Bricktown", f"customers/{CID}/assetGroups/6768556067"),
    ("Tinton Falls", f"customers/{CID}/assetGroups/6768523564"),
    ("Sea Girt", f"customers/{CID}/assetGroups/6768559847"),
]


def main():
    print(f"=== APPLYING AUDIENCE SIGNALS TO PMAX ASSET GROUPS IN {CID} ===")
    client = build_client(LOGIN_MCC)
    ags_service = client.get_service("AssetGroupSignalService")

    results = []
    for loc_name, ag_rn in ASSET_GROUPS:
        print(f"Applying audience signal to {loc_name} ({ag_rn})...")
        op = client.get_type("AssetGroupSignalOperation")
        signal = op.create
        signal.asset_group = ag_rn
        signal.audience.audience = AUDIENCE_RN

        res = ags_service.mutate_asset_group_signals(customer_id=CID, operations=[op])
        sig_rn = res.results[0].resource_name
        print(f" -> Success: {sig_rn}")
        results.append({"location": loc_name, "asset_group": ag_rn, "signal": sig_rn})

    receipt = {
        "date": date.today().isoformat(),
        "customer_id": CID,
        "audience": AUDIENCE_RN,
        "signals": results,
    }
    out_file = Path("launches/auto-image-remote-start/pmax_audience_signals_result.json")
    out_file.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"\nWROTE {out_file}")


if __name__ == "__main__":
    main()
