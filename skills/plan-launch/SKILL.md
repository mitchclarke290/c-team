---
name: plan-launch
description: Write a dry-run launch packet from intake + a brief (slug or Doc). No Ads mutations.
---

# Plan launch

Read `launches/<slug>/intake.json` and the brief (B-Team `brief.json` or the ingested Doc). Write only:

- `launches/<slug>/plan.json`
- `launches/<slug>/plan.md`

If `intake.accounts_status` is `blocked`, still draft structure from the brief but mark the plan **BLOCKED — missing account IDs** and list every missing field. Do not invent IDs.

## plan.md must be echo-ready

Mitchell should be able to reply "yes" to this text. Include:

- Brief source (slug and/or Doc URL)
- Google Ads **MCC** (`login-customer-id`) and **client customer ID**
- Meta IDs when Meta is on the brief (BM, `act_…`, Page, IG, pixel)
- Each campaign: platform, type, name, daily budget, geo as **labels from the brief** (do not invent zips)
- Each ad group / ad set: name, landing page URL from the brief
- Counts: keywords, RSA headlines/descriptions, Meta primary texts — as in the brief, not more
- Status: **PAUSED** unless the request said go live
- What this plan will not do (no Janitor cleanup, no Doc fill, no extra platforms)

## plan.json

Machine-readable mirror. Copy `accounts` from intake. No invented targeting IDs. If the brief has `geo_needs_confirmation: true`, copy that flag.

Do not mutate ad accounts. Do not write into `../b-team/`.
