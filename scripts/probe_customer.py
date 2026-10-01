#!/usr/bin/env python3
"""Read-only probe: customer sits under the named MCC."""
from __future__ import annotations

import argparse
import sys

from gads_client import PROD_MCC, TEST_CUSTOMER_ID, build_client, digits_only, gaql


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--login-customer-id", default=PROD_MCC)
    p.add_argument("--customer-id", default=TEST_CUSTOMER_ID)
    args = p.parse_args()
    login = digits_only(args.login_customer_id)
    cid = digits_only(args.customer_id)
    client = build_client(login)
    rows = gaql(
        client,
        cid,
        "SELECT customer.id, customer.descriptive_name, customer.manager, "
        "customer.test_account, customer.currency_code, customer.time_zone, "
        "customer.status FROM customer LIMIT 1",
    )
    if not rows:
        print("NO_ROWS")
        return 1
    c = rows[0].customer
    print(
        f"id={c.id} name={c.descriptive_name!r} manager={c.manager} "
        f"test_account={c.test_account} currency={c.currency_code} "
        f"tz={c.time_zone} status={c.status} login_mcc={login}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as ex:
        print(f"PROBE_FAILED: {ex}", file=sys.stderr)
        raise
