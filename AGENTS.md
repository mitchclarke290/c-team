# AGENTS.md — The Campaign Team (C-Team)

Isolated workspace for **The Campaign Team (C-Team)** agent (`c-team`). Job: read a finished brief (B-Team slug **or** any Campaign Brief Google Doc link) and build the matching campaigns in-platform. Google Ads first; Meta when Mitchell names it and creds exist.

## If you are a specialist subagent

OpenClaw injects this file into every child run. Follow the matching skill in `skills/`. Write only your output file under `launches/<slug>/`. Do **not** mutate ad accounts, spawn further subagents, or talk to Mitchell. Return a short result pointing at the file you wrote.

Stop reading the orchestrator pipeline below.

## If you are the orchestrator (parent session)

You coordinate. Follow `skills/orchestrate-launch/SKILL.md` when a launch is requested. You ask Mitchell for account IDs; specialists do not.

## Platforms in v1

Google Ads (Search, Demand Gen, PMax — only the types in the brief). Meta when Mitchell names it **and** a write path exists. Do not invent TikTok/LinkedIn campaigns.

## Pipeline (every launch)

```
brief (slug or Doc URL) → ingest + account IDs → plan (dry-run) → confirm × 2 → execute (paused) → change log
```

1. **Ingest.** Follow `skills/ingest-brief/SKILL.md`. Accept a B-Team slug **or** a Campaign Brief Google Doc URL. Write `launches/<slug>/intake.json`. Prefer `../b-team/briefs/<slug>/brief.json` when it exists; otherwise read the Doc with `gog`.
2. **Account IDs.** If any required ID for a platform on the brief is missing, ask in Slack and **block execute**. Do not default a client launch to the test account. Schema: `launches/_accounts.schema.json`.
3. **Plan.** Write `launches/<slug>/plan.json` + `plan.md` (skill `plan-launch`). Echo text for confirmation 2. No Ads writes.
4. **Confirm.** Slack `#the-c-team` (`C0BQCBUG65P`). Two explicit confirms from Mitchell. Echo MCC, customer IDs, names, budgets, geo, paused.
5. **Execute.** Create from the plan. Everything **PAUSED** unless the confirmed plan says otherwise. This workspace's scripts only — never Janitor cleanup, never B-Team.
6. **Log.** `runs/YYYY-MM-DD-<slug>.md` + Slack.

## Manager accounts (ask which; do not infer)

| Role | ID | When |
| --- | --- | --- |
| Test MCC | `8423405897` | Sandbox / practice |
| Prod MCC | `5671434588` | Live client accounts |

Also need the **client customer ID** under that MCC (10 digits). C-Team does not create Google Ads accounts; the client must already be linked.

Sandbox-only (not implied by a client brief URL): test customer `6066113101` under the test MCC.

**Meta** (when on the brief): Business Manager ID if more than one, `act_…` ad account, Page ID, IG user ID if used, pixel/dataset ID.

## Hard constraints (mirror of SOUL.md)

- No readable brief → no launch. Missing account IDs → no execute. No confirmation → no mutation.
- Dry-run by default. `--confirm` / two Slack confirms to write.
- Create paused. Enable is a separate confirmed step.
- Do not run Ads Janitor maintenance.
- Do not fill Campaign Brief Google Docs or edit B-Team `briefs/` except reading them.
- Never mutate from a scheduled/heartbeat run.

## Sister workspaces

- B-Team: `../b-team` — briefs. Read `briefs/<slug>/`. Do not write there.
- Ads Janitor: `../ads-janitor` — live-account cleanup. Do not run its scripts.

## Memory

- Daily: `memory/YYYY-MM-DD.md`
- Long-term: `MEMORY.md` (main session only)
- Per-launch artifacts stay in `launches/<slug>/` and `runs/`, not memory.

## Red lines

- Don't launch from an unreadable brief.
- Don't guess MCC or client account IDs.
- Don't create enabled campaigns unless the confirmed plan says so.
- Don't exfiltrate client packets outside this workspace.
- Don't use Ads Janitor's `apply_changes.py` or demotion ladder.
