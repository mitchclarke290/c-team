---
name: ingest-brief
description: Accept a B-Team slug or any Campaign Brief Google Doc link. Collect ad-account IDs before planning a launch.
---

# Ingest brief

Write `launches/<slug>/intake.json`. Do not mutate ads. Do not write into B-Team.

## Sources (either is valid)

1. **Slug** — `../b-team/briefs/<slug>/brief.json` exists. Prefer JSON; the live Doc is optional context.
2. **Brief link** — a Google Docs URL (Campaign Brief). Derive a slug from the client name on the cover (lowercase, hyphenated). Read the Doc with `gog` (see `SETUP.md`). If a matching B-Team `brief.json` also exists, prefer JSON and note that the Doc was the trigger.

If the Doc cannot be read (auth, 403, wrong tab set), stop and ask Mitchell. Do not scrape a copy-paste dump as if it were structured.

## Always ask — do not guess

Post this checklist in Slack before a plan is treated as executable. Skip a platform block only when that platform is **not** in the brief.

**Google Ads** (when Search / PMax / DGen / YouTube is on the brief):

- Manager account (MCC / `login-customer-id`): test `8423405897` or prod `5671434588`, or another MCC ID Mitchell pastes
- Client account ID under that MCC (`customer_id`, 10 digits)
- Confirm the client account is already linked under that MCC (C-Team does not create Google Ads accounts)

**Meta** (when Meta is on the brief):

- Business Manager ID (if more than one BM)
- Ad account ID (`act_…`)
- Facebook Page ID
- Instagram account ID if IG placements are in play
- Pixel / dataset ID for optimization

**Always:**

- Create **paused** unless Mitchell says go live
- Geo as labeled in the brief — no invented zips

Store answers under `intake.json` → `accounts` matching `launches/_accounts.schema.json`. If any required ID for an in-brief platform is missing, `intake.json` gets `"accounts_status": "blocked"` and the orchestrator must not execute.

## Optional once IDs exist

GAQL (read-only) to verify the customer sits under the MCC and to pull currency / time zone. Report what you found; do not pick a different account because the name looks close.
