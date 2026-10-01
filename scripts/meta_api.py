"""Meta Marketing API helpers. Dry-run callers must not require a token."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION", "v23.0").strip() or "v23.0"

META_TYPES = {
    "awareness": {
        "objective": "OUTCOME_AWARENESS",
        "optimization_goal": "REACH",
        "destination_type": None,
        "promoted": None,
    },
    "traffic": {
        "objective": "OUTCOME_TRAFFIC",
        "optimization_goal": "LINK_CLICKS",
        "destination_type": "WEBSITE",
        "promoted": None,
    },
    "engagement": {
        "objective": "OUTCOME_ENGAGEMENT",
        "optimization_goal": "POST_ENGAGEMENT",
        "destination_type": None,
        "promoted": "page",
    },
    "leads": {
        "objective": "OUTCOME_LEADS",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted": "pixel",
    },
    "app": {
        "objective": "OUTCOME_APP_PROMOTION",
        "optimization_goal": "APP_INSTALLS",
        "destination_type": None,
        "promoted": "app",
    },
    "sales": {
        "objective": "OUTCOME_SALES",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "destination_type": "WEBSITE",
        "promoted": "pixel",
    },
}

ALIASES = {
    "outcome_awareness": "awareness",
    "outcome_traffic": "traffic",
    "outcome_engagement": "engagement",
    "outcome_leads": "leads",
    "outcome_app_promotion": "app",
    "outcome_sales": "sales",
    "conversions": "sales",
    "lead": "leads",
}

CTA_KEYS = {
    "LEARN_MORE",
    "SHOP_NOW",
    "SIGN_UP",
    "BOOK_TRAVEL",
    "CONTACT_US",
    "DOWNLOAD",
    "GET_OFFER",
    "GET_QUOTE",
    "SUBSCRIBE",
    "APPLY_NOW",
    "BUY_NOW",
    "ORDER_NOW",
    "WATCH_MORE",
    "SEND_MESSAGE",
    "CALL_NOW",
    "GET_DIRECTIONS",
    "LISTEN_NOW",
    "OPEN_LINK",
}

GENDER_IDS = {"male": 1, "female": 2}


def die(msg: str) -> None:
    sys.exit(msg)


def meta_type(camp: dict) -> str:
    raw = str(camp.get("type") or "").lower().strip()
    return ALIASES.get(raw, raw)


def act_digits(value: str) -> str:
    return re.sub(r"\D", "", value or "")


def load_token() -> str:
    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    if token:
        return token
    env_file = Path.home() / ".openclaw" / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("META_ACCESS_TOKEN="):
                token = line.split("=", 1)[1].strip().strip('"')
                if token:
                    return token
    die("META_ACCESS_TOKEN is not set (env or ~/.openclaw/.env). Spreadsheet import is still available.")


def graph(method: str, path: str, token: str, body: dict | None = None) -> dict:
    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{path.lstrip('/')}"
    data = None
    headers = {"Authorization": f"Bearer {token}"}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read().decode()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        die(f"Meta API {exc.code} {method} {path}: {detail}")
