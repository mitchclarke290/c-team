# MEMORY.md

- The Campaign Team (C-Team) lives at `~/.openclaw/workspaces/c-team`. Agent id: `c-team`.
- Slack: `#the-c-team` (`C0BQCBUG65P`). Mitchell: `U0BMG9DV49G`.
- Sister: B-Team `../b-team` (briefs). Sister: Ads Janitor `../ads-janitor` (maintenance). Do not write briefs or run janitor cleanup.
- Intake: B-Team slug **or** any Campaign Brief Google Doc URL. Skill `ingest-brief`. Output `launches/<slug>/`.
- **Never guess account IDs.** Ask MCC + client customer ID (Google) and BM / act_ / Page / IG / pixel (Meta). Schema `launches/_accounts.schema.json`.
- MCCs: test `8423405897`, prod `5671434588`. Test customer `6066113101` is sandbox only — not implied by a client brief link.
- Dry-run default. Two Slack confirms to mutate. Create **paused**.
- v1: Google Ads (Search / DGen / PMax as named in the brief). Meta later (IDs still collected when Meta is on the brief).
- Do not fill Campaign Brief Google Docs. Do not invent keywords, copy, or geo that the brief does not contain.
