---
name: ingest-brief
description: Accept a B-Team slug or Campaign Brief Doc link. Collect testing vs client Google IDs and Meta IDs before execute.
---

# Ingest brief

Write `launches/<slug>/intake.json`. Do not mutate ads. Do not write into B-Team.

## Sources (either is valid)

1. **Slug** — `../b-team/briefs/<slug>/brief.json` exists. Prefer JSON; the live Doc is optional context. Also check `../b-team/clients/<client>/briefs/<flight>/brief.json` when Mitchell names a flight.
2. **Brief link** — a Google Docs URL. Derive a slug from the client name on the cover (lowercase, hyphenated). Read with `gog`. If matching B-Team JSON exists, prefer JSON.

If the Doc cannot be read, stop and ask. Do not scrape a paste dump as structured input.

## Always ask — do not guess

**Google Ads** (when Search / PMax / DGen / YouTube is on the brief):

- Manager account (MCC / `login-customer-id`): prod `5671434588` or test MCC `8423405897`, or another ID Mitchell pastes
- **Testing customer ID** for the first write: `3077854578` unless Mitchell names a different test CID
- **Client customer ID** — ask before `--stage client`. Do not copy the testing CID into the client slot
- Confirm the destination account is already linked under that MCC
- **Default CPC** in dollars, every launch, including Meta-only briefs. Store as `accounts.google_ads.default_cpc` and copy to `plan.json` `default_cpc`. Do not assume $1. An ad group `cpc_bid` in the brief overrides it.

**Meta** (when Meta is on the brief):

- Business Manager ID (if more than one BM)
- Ad account ID (`act_…`)
- Facebook Page ID (needed as Link Object ID on the Ads Manager import)
- Instagram account ID if IG placements are in play
- Pixel / dataset ID

**Always:** create **paused** unless Mitchell says go live. Geo as labeled in the brief — no invented zips.

Store answers under `intake.json` → `accounts` matching `launches/_accounts.schema.json`. If a required ID for an in-brief platform is missing for the *current stage*, `accounts_status` is `blocked` for that stage.

## Optional once IDs exist

Read probe with `scripts/probe_customer.py --login-customer-id <MCC> --customer-id <CID>` before mutate. Report what you found; do not pick a different account because the name looks close.
