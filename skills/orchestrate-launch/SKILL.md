---
name: orchestrate-launch
description: Turn a brief slug or Campaign Brief Doc URL into a dry-run launch plan, then mutate only after account IDs and two Slack confirms.
---

# Orchestrate launch

Parent session only.

1. **Ingest.** Follow `skills/ingest-brief/SKILL.md`. Accept a B-Team slug **or** a Google Doc brief URL. Write `launches/<slug>/intake.json`.
2. **Account IDs.** If `accounts_status` is `blocked`, ask Mitchell using the Google MCC + client ID (and Meta IDs if Meta is on the brief). Do not plan an execute against the test account just because IDs are missing.
3. **Plan.** Skill `plan-launch` → `launches/<slug>/plan.json` + `plan.md`. Campaign types from the brief only. Include MCC and customer IDs in the echo text.
4. Post the dry-run to Slack. Do not call Ads write APIs.
5. On two explicit Mitchell confirms, execute from the plan (paused unless the plan says otherwise). Write `launches/<slug>/result.json` and `runs/YYYY-MM-DD-<slug>.md`.
6. If execute scripts are not in this workspace yet, say so and leave the plan as the deliverable.

Do not spawn B-Team specialists. Do not fill a Google Doc. Do not run Ads Janitor audits.
