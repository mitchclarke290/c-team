#!/usr/bin/env python3
"""Google Ads client for C-Team. Do not import Ads Janitor scripts."""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
SCRIPTS = WORKSPACE / "scripts"
LAUNCHES = WORKSPACE / "launches"
RUNS = WORKSPACE / "runs"

# Mitchell 2026-09-16: practice writes land here. Not a client default.
TEST_CUSTOMER_ID = "3077854578"
# MCC he named for live-edit practice. Still required on every client echo.
PROD_MCC = "5671434588"
# Legacy sandbox under the test MCC — not C-Team practice going forward.
LEGACY_SANDBOX_CUSTOMER_ID = "6066113101"
TEST_MCC = "8423405897"

ADC_DEFAULT = "/Users/mitchellclarke/.config/gcloud/application_default_credentials.json"


def digits_only(value: str) -> str:
    return re.sub(r"\D", "", value or "")


def load_developer_token() -> str:
    token = os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN", "").strip()
    if token:
        return token
    env_file = Path.home() / ".openclaw" / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("GOOGLE_ADS_DEVELOPER_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"')
    sys.exit("GOOGLE_ADS_DEVELOPER_TOKEN not set (env or ~/.openclaw/.env)")


def build_client(login_customer_id: str):
    from google.ads.googleads.client import GoogleAdsClient
    import google.auth

    login = digits_only(login_customer_id)
    if len(login) != 10:
        sys.exit(f"login_customer_id must be 10 digits, got {login_customer_id!r}")

    os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", ADC_DEFAULT)
    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/adwords"])
    return GoogleAdsClient(
        credentials=creds,
        developer_token=load_developer_token(),
        login_customer_id=login,
        use_proto_plus=True,
    )


def gaql(client, customer_id: str, query: str):
    svc = client.get_service("GoogleAdsService")
    rows = []
    for batch in svc.search_stream(customer_id=digits_only(customer_id), query=query):
        rows.extend(batch.results)
    return rows
