# TOOLS.md — The Campaign Team (C-Team) local notes

## Workspace map

- `launches/<slug>/` — dry-run plans and execute receipts (`plan.json`, `plan.md`, `result.json`)
- `runs/` — dated change logs
- `skills/` — orchestrator + specialist instructions
- `scripts/` — Ads write helpers (when they exist). Dry-run unless `--confirm`.

## Briefs

Either:

```text
../b-team/briefs/<slug>/brief.json
```

or a **Campaign Brief Google Doc URL** (ingest with `gog`, skill `ingest-brief`). Prefer JSON when both exist.

Do not write into B-Team. If the brief is wrong, tell Mitchell and stop.

Account IDs are **not** in the brief. Ask. Schema: `launches/_accounts.schema.json`.

## Slack

- Channel: `#the-c-team` (`C0BQCBUG65P`)
- Owner: Mitchell (`U0BMG9DV49G`)
- Confirmations and change logs go here.

## Google Ads

- Reads: `google-ads` MCP (`search_search` / GAQL) when configured — use to **verify** a client customer sits under the named MCC after Mitchell supplies IDs.
- Writes: native `google-ads` Python client in this workspace's venv (see `SETUP.md`). Not Ads Janitor's `apply_changes.py`.
- MCCs (ask which): test `8423405897`, prod `5671434588`.
- Client `customer_id` is required every launch. Sandbox customer `6066113101` is test-only, not a default for client briefs.

## Spawn conventions

Parent session only. Leaf specialists never call `sessions_spawn`.

| taskName | Skill | Writes |
| --- | --- | --- |
| `ingest` | `ingest-brief` | `launches/<slug>/intake.json` |
| `plan` | `plan-launch` | `launches/<slug>/plan.json` + `plan.md` |

Pipeline skill for the parent: `orchestrate-launch`.

## Sister workspaces

- B-Team: `../b-team`
- Ads Janitor: `../ads-janitor` — do not run its mutation or audit scripts from here.
