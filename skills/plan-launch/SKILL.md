---
name: plan-launch
description: Write a dry-run launch packet from intake + brief. No Ads mutations.
---

# Plan launch

Read `launches/<slug>/intake.json` and the brief. Write only:

- `launches/<slug>/plan.json`
- `launches/<slug>/plan.md`

If `intake.accounts_status` is `blocked` for the current stage, still draft structure from the brief but mark **BLOCKED — missing account IDs** and list every missing field. Do not invent IDs.

## plan.md must be echo-ready

Mitchell should be able to confirm this text in stages.

**Stage A — test write**

- Brief source (slug and/or Doc URL)
- Google Ads MCC (`login-customer-id`)
- Testing customer ID (`3077854578` unless Mitchell named another)
- Meta import path when Meta is on the brief (`meta_ads_manager_import.xlsx`), plus BM / `act_…` / Page / IG / pixel if known
- Default CPC in dollars (`default_cpc`), the number Mitchell just gave. Never $1 unless he said $1.
- Each campaign: platform, type, name, daily budget, geo **labels from the brief** (and `geo_target_constant_ids` only if present in the brief — never invent)
- Each ad group / ad set: name, landing page URL from the brief
- Counts: keywords, RSA headlines/descriptions, Meta primary texts — as in the brief, not more. When the brief has more text assets than the ad type allows, the executable set is the first ones up to that max. Keep the rest on the plan as reserve.
- Status: **PAUSED**
- What this plan will not do (no Janitor cleanup, no Doc fill, no TikTok/LinkedIn; no smart/local/local-services Google creates)

**Stage B — client write (fill later)**

- Client customer ID: *ask; do not use the testing CID*
- Same create set, paused
- Requires **three** Slack confirms after the CID is on the echo

## plan.json

Machine-readable mirror for `scripts/execute_plan.py` and `scripts/execute_meta.py`. Shape: `scripts/plan.schema.json`. Copy `accounts` from intake. Google campaigns need `geo_target_constant_ids` from a confirmed source — labels-only geo must stay non-executable. Meta campaigns set `"platform": "meta"` and `ad_sets[].ads[]` with paired copy plus `image_path` or `image_hash`. Country codes only from the brief. If the brief has `geo_needs_confirmation: true`, copy that flag.

Do not mutate ad accounts. Do not write into `../b-team/`.
