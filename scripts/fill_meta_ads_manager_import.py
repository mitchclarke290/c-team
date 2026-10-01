#!/usr/bin/env python3
"""
Fill Meta Ads Manager import template (AdsManagerTemplate_v2.3.xltx) from a brief.

Copy only. Does not invent headlines, geo zips, or image hashes.
Writes launches/<slug>/meta_ads_manager_import.xlsx for Mitchell to upload.
Default status PAUSED.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from openpyxl import load_workbook

from gads_client import LAUNCHES, WORKSPACE

TEMPLATE = WORKSPACE / "Import Templates" / "AdsManagerTemplate_v2.3.xltx"
SHEET = "Ads Manager Template"


def text_of(item) -> str:
    if isinstance(item, dict):
        return str(item.get("text") or "").strip()
    return str(item or "").strip()


def better_meta_daily(brief: dict) -> float | None:
    for tier in (brief.get("budget") or {}).get("tiers") or []:
        if str(tier.get("name") or "").lower() != "better":
            continue
        for line in tier.get("lines") or []:
            plat = str(line.get("platform") or "").lower()
            if plat == "meta":
                return float(line["suggested_ad_spend"])
    return None


def cycle(items: list[str], n: int) -> str:
    if not items:
        return ""
    return items[n % len(items)]


def gender_cell(audience: dict) -> str:
    genders = audience.get("gender") or []
    labels = [str(g.get("label") or g.get("id") or "") for g in genders]
    if not labels or any(x.lower() in ("all", "all genders") for x in labels):
        return ""
    return ",".join(labels)


def age_bounds(audience: dict) -> tuple[str, str]:
    ages = audience.get("age_range") or []
    mins, maxs = [], []
    for a in ages:
        if isinstance(a, dict):
            if a.get("min") is not None:
                mins.append(int(a["min"]))
            if a.get("max") is not None:
                maxs.append(int(a["max"]))
    return (str(min(mins)) if mins else "", str(max(maxs)) if maxs else "")


def interest_labels(audience: dict) -> str:
    labels = []
    for row in audience.get("interests_behaviors") or []:
        lab = row.get("label") if isinstance(row, dict) else str(row)
        if lab:
            labels.append(str(lab))
    return ";".join(labels)


def pick_audience(brief: dict, ad_set: dict) -> dict:
    audiences = ((brief.get("targeting") or {}).get("meta") or {}).get("audiences") or []
    want = (ad_set.get("audience") or "").lower()
    for a in audiences:
        if str(a.get("name") or "").lower() == want:
            return a
    return audiences[0] if audiences else {}


def objective_from_brief(brief: dict) -> tuple[str, str, str]:
    goal = str((brief.get("cover") or {}).get("campaign_goal") or "").lower()
    if "lead" in goal:
        return "Website Conversions", "OFFSITE_CONVERSIONS", "IMPRESSIONS"
    return "Traffic", "LINK_CLICKS", "IMPRESSIONS"


def cta_from(ad_set: dict, brief: dict) -> str:
    raw = ad_set.get("cta") or ((brief.get("copy") or {}).get("mads") or {}).get("cta") or ""
    raw = str(raw).upper().replace(" ", "_")
    return raw or "LEARN_MORE"


def build_rows(brief: dict, page_id: str) -> list[dict]:
    mads = ((brief.get("copy") or {}).get("mads") or {})
    ad_sets = mads.get("ad_sets") or []
    if not ad_sets:
        sys.exit("brief has no copy.mads.ad_sets")
    meta_t = (brief.get("targeting") or {}).get("meta") or {}
    special = meta_t.get("special_ad_category") or "NONE"
    cover = brief.get("cover") or {}
    client = cover.get("client_name") or brief.get("slug") or "Campaign"
    flight = (cover.get("estimated_flight") or {})
    start = flight.get("start") or ""
    stop = flight.get("end") or ""
    daily = better_meta_daily(brief)
    objective, opt_goal, billing = objective_from_brief(brief)
    campaign_name = f"{client} | Meta"
    rows = []
    for ad_set in ad_sets:
        audience = pick_audience(brief, ad_set)
        geos = audience.get("geo_targets") or []
        regions = "; ".join(str(g) for g in geos)
        age_min, age_max = age_bounds(audience)
        bodies = [text_of(x) for x in (ad_set.get("primary_text") or []) if text_of(x)]
        headlines = [text_of(x) for x in (ad_set.get("headlines") or []) if text_of(x)]
        descs = [text_of(x) for x in (ad_set.get("descriptions") or []) if text_of(x)]
        if not bodies:
            sys.exit(f"ad set {ad_set.get('name')!r} has no primary_text")
        lp = ad_set.get("landing_page") or ""
        cta = cta_from(ad_set, brief)
        set_name = ad_set.get("unit_heading") or ad_set.get("name")
        for i, body in enumerate(bodies):
            rows.append(
                {
                    "Campaign Name": campaign_name,
                    "Campaign Status": "PAUSED",
                    "Special Ad Categories": special,
                    "Campaign Objective": objective,
                    "Buying Type": "AUCTION",
                    "Campaign Daily Budget": daily if daily is not None else "",
                    "Campaign Bid Strategy": "Highest volume or value",
                    "Campaign Start Time": start,
                    "Campaign Stop Time": stop,
                    "Ad Set Run Status": "PAUSED",
                    "Ad Set Name": set_name,
                    "Ad Set Time Start": start,
                    "Ad Set Time Stop": stop,
                    "Link Object ID": page_id,
                    "Link": lp,
                    "Countries": "US",
                    "Regions": regions,
                    "Gender": gender_cell(audience),
                    "Age Min": age_min,
                    "Age Max": age_max,
                    "Broad Category Clusters": interest_labels(audience),
                    "Custom Audiences": "; ".join(
                        str(x) for x in (audience.get("custom_audiences") or [])
                    ),
                    "Publisher Platforms": "facebook,instagram",
                    "Optimization Goal": opt_goal,
                    "Billing Event": billing,
                    "Ad Set Bid Strategy": "Highest volume or value",
                    "Ad Status": "PAUSED",
                    "Ad Name": f"{set_name} | {i + 1}",
                    "Title": cycle(headlines, i),
                    "Body": body,
                    "Link Description": cycle(descs, i),
                    "Call to Action": cta,
                }
            )
    return rows


def write_xlsx(rows: list[dict], dest: Path) -> None:
    if not TEMPLATE.exists():
        sys.exit(f"missing template: {TEMPLATE}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(TEMPLATE)
    ws = wb[SHEET]
    headers = [cell.value for cell in ws[1]]
    header_index = {h: i + 1 for i, h in enumerate(headers) if h}
    for r_i, row in enumerate(rows, start=2):
        for key, val in row.items():
            col = header_index.get(key)
            if col is None:
                sys.exit(f"template missing column {key!r}")
            ws.cell(r_i, col, val)
    dest.unlink(missing_ok=True)
    wb.save(dest)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--brief", required=True)
    p.add_argument("--slug")
    p.add_argument("--page-id", default="", help="Facebook Page ID → Link Object ID")
    p.add_argument("--out")
    args = p.parse_args()
    brief_path = Path(args.brief).resolve()
    brief = json.loads(brief_path.read_text())
    slug = args.slug or brief.get("slug") or brief_path.parent.name
    rows = build_rows(brief, args.page_id)
    dest = Path(args.out).resolve() if args.out else (LAUNCHES / slug / "meta_ads_manager_import.xlsx")
    write_xlsx(rows, dest)
    print(f"WROTE {dest} rows={len(rows)} paused=true")
    print("Image Hash / Image File Name left blank — attach creatives in Ads Manager.")
    if not args.page_id:
        print("Link Object ID blank — pass --page-id when you have the Page ID.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
