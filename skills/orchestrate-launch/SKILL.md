---
name: orchestrate-launch
description: Ingest a brief, dry-run, write paused to the testing CID, then client write after three confirms; Meta via Ads Manager import until API exists.
---

# Orchestrate launch

Parent session only.

## Google write sequence (Mitchell 2026-09-16)

```
brief → ingest + roster lookup → plan (dry-run) → 2 confirms → write PAUSED to testing CID
    → echo roster client CID → 3 confirms → write PAUSED to client CID
    → QA approval → confirm delete → remove test write
```

1. **Ingest.** `skills/ingest-brief/SKILL.md`. Slug or Campaign Brief Doc URL. `launches/<slug>/intake.json`.
2. **Account IDs.** Read `~/.openclaw/workspaces/clients/clients.json`. Live MCC is `googleAdsLoginCustomerId` (`5671434588`). Testing Google writes use that MCC and testing CID `3077854578`. Do not treat that CID as a live client. Match the client name or slug to `clients[].name`. One `googleCustomerIds` value is the client customer id: store it, echo it, and do not ask which id. Several ids: list them and ask which one. None, or no name match: say the roster has no Google id and ask. Never default a client launch to the test CID. **Also ask for the default CPC in dollars** on every launch. Store it as `default_cpc`. Do not assume $1. Schema: `launches/_accounts.schema.json`. Use `metaAdAccountIds` the same way for the live Meta ad account.
3. **Plan.** `plan-launch` → `plan.json` + `plan.md`. Campaign types from the brief only. Echo MCC, testing CID, the roster client CID, and default CPC.
4. Post the dry-run. No Ads writes.
5. **Test write.** Two explicit Mitchell confirms. Then `scripts/execute_plan.py --stage test --confirm` (paused). Receipt: `launches/<slug>/test_result.json` + `runs/`.
6. **Client write.** Use the roster customer id from intake. Echo MCC, **client** CID, names, budgets, geo, paused. **Three** explicit confirms. Then `execute_plan.py --stage client --confirm`. Receipt: `launches/<slug>/result.json`. Ask for a customer id only when the roster has several, or none.
7. **QA.** Before calling a Google write done, if the brief has a creative folder or named images, query `ad_group_asset` for enabled `AD_IMAGE` links. A count of 0 is a failed launch, not a finished one. Single-offer campaigns also link those images on the campaign. Search accepts square 1:1 and landscape 1.91:1. Record asset id, name, and dimensions in the receipt. Then wait for Mitchell's QA pass on the client account.
8. **Delete test write.** One confirm after QA. `scripts/delete_test_write.py --receipt launches/<slug>/test_result.json --confirm`. Test CID only.

`execute_plan.py` writes the Google types in the plan: search, display, shopping, video, pmax, dgen, app, hotel, travel. Refused: smart, local, local_services. Missing assets or geo IDs fail the script; do not fill them in.

## Meta

`META_ACCESS_TOKEN` is in `~/.openclaw/.env`. `scripts/meta_api.py` loads it from that file even when the shell environment is empty. Use `scripts/execute_meta.py` with the same confirm gates. `--stage test` needs `accounts.meta.testing_ad_account_id` (ask; no default). `--stage client` needs `ad_account_id` and refuses the testing account. After QA, `scripts/delete_meta_test_write.py --confirm` removes the test campaigns.

If the token is missing, do not call the Marketing API. Fill the Ads Manager template:

`scripts/fill_meta_ads_manager_import.py --brief <brief.json> --slug <slug> [--page-id <id>]`

Template: `Import Templates/AdsManagerTemplate_v2.3.xltx`. Output: `launches/<slug>/meta_ads_manager_import.xlsx`. Status **PAUSED**. Copy and geo **labels** from the brief only. Image hashes stay blank unless the brief has them. Mitchell uploads. Still collect BM / `act_…` / Page / IG / pixel on intake.

## Hard stops

No readable brief → stop. Missing testing MCC → no test write. Missing client CID → no client write. Wrong confirm count → no mutate. Scripts dry-run unless `--confirm`.

Do not spawn B-Team specialists. Do not fill a Google Doc. Do not run Ads Janitor. Never mutate from a heartbeat.
