# SETUP.md — The Campaign Team (C-Team)

## 1. OpenClaw agent

Registered in `~/.openclaw/openclaw.json`:

- Agent id: `c-team`
- Workspace: `~/.openclaw/workspaces/c-team`
- Slack binding: channel `C0BQCBUG65P` (`#the-c-team`), `requireMention: false`
- Agent-to-agent allow-list includes `c-team`

Gateway reload (or restart) after JSON edits so the binding sticks.

## 2. Google Ads (same GCP project as Ads Janitor)

Reuse **`ad-ops-maintenance-agents`**. Janitor and C-Team share ADC + developer token; they do **not** share scripts.

- ADC: `~/.config/gcloud/application_default_credentials.json`
- Dev token: `GOOGLE_ADS_DEVELOPER_TOKEN` in the OpenClaw env (Basic access is enough for production mutates)

**Routing is per launch, not a global OpenClaw map.** Each write client is built with:

- `login_customer_id` = the MCC Mitchell named
- `customer_id` on every search/mutate = the client account under that MCC

You do not pre-register client accounts in `openclaw.json`. The MCP env `GOOGLE_ADS_LOGIN_CUSTOMER_ID=8423405897` is the **test** MCC for Janitor reads — C-Team scripts must not treat it as the default for a client brief.

Still required on the Google Ads side (not OpenClaw routing):

1. The Google user behind ADC can already open that MCC in the UI.
2. The client account is already **linked** under that MCC.
3. A read probe (`SELECT customer.id, customer.descriptive_name FROM customer`) with those two IDs succeeds before any mutate.

Sandbox-only leftover: test MCC `8423405897` / customer `6066113101`. C-Team practice writes (Mitchell 2026-09-16): prod MCC `5671434588` / customer `3077854578`.

Workspace venv (when write scripts exist):

```bash
cd ~/.openclaw/workspaces/c-team
python3 -m venv .venv
.venv/bin/pip install google-ads google-auth
```

Do not point C-Team at Ads Janitor's `.venv` for launches. Do not run `create_test_campaign.py` from the janitor workspace as a substitute for a brief-driven launch.

## 3. Reading a brief link

A Slack message may be a **Campaign Brief Google Doc URL** instead of a B-Team slug. C-Team reads it with `gog` (same Desktop OAuth path as B-Team, project `ad-ops-maintenance-agents`).

```bash
gog docs cat <docId>
gog docs list-tabs <docId>
```

If `gog` is not authenticated in this environment, ask Mitchell — do not paste the whole Doc by hand into the plan.

## 4. Meta

`META_ACCESS_TOKEN` lives in `~/.openclaw/.env`. Paused creates go through `scripts/execute_meta.py` (same confirm gates as Google; test stage needs `accounts.meta.testing_ad_account_id`). The script reads that file directly. If the token is missing, execute is the Ads Manager spreadsheet:

```bash
.venv/bin/python scripts/fill_meta_ads_manager_import.py --brief <brief.json> --slug <slug> [--page-id <id>]
```

Template: `Import Templates/AdsManagerTemplate_v2.3.xltx`. Output: `launches/<slug>/meta_ads_manager_import.xlsx` (PAUSED). IDs still required on intake when Meta is on the brief.

## 5. Launch sequence

1. Mitchell drops a B-Team slug **or** a brief Doc link.
2. C-Team ingests (MCC + testing CID `3077854578`; Meta IDs if needed).
3. Dry-run `plan.md`.
4. Two confirms → paused Google write to the testing CID (`execute_plan.py`). Meta the same way via `execute_meta.py` when the token exists.
5. Ask client CID → echo → three confirms → paused write to the client CID.
6. QA from Mitchell → confirm → delete the test write.
7. Change log in Slack + `runs/`.
