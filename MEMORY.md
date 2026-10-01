# MEMORY.md

- The Campaign Team (C-Team) lives at `~/.openclaw/workspaces/c-team`. Agent id: `c-team`.
- Slack: `#the-c-team` (`C0BQCBUG65P`). Mitchell: `U0BMG9DV49G`.
- Sister: B-Team `../b-team` (briefs). Sister: Ads Janitor `../ads-janitor` (maintenance). Do not write briefs or run janitor cleanup.
- Intake: B-Team slug **or** any Campaign Brief Google Doc URL. Skill `ingest-brief`. Output `launches/<slug>/`.
- **Never guess account IDs.** Ask MCC + testing CID + client CID (Google) and BM / act_ / Page / IG / pixel (Meta). Schema `launches/_accounts.schema.json`.
- MCCs: test `8423405897`, prod `5671434588`.
- Google testing CID going forward (Mitchell 2026-09-16): `3077854578` under prod MCC `5671434588` (probe: `Live Test Account`, enabled). Do not use as a live client. Retired for this purpose: `1657939311` (deactivated) and sandbox `6066113101`.
- Google mutate sequence: dry-run → 2 confirms → paused test write → ask client CID → 3 confirms → paused client write → QA → confirm → delete test write. Scripts: `execute_plan.py`, `delete_test_write.py`. Writers: search, display, shopping, video, pmax, dgen, app, hotel, travel. Refused: smart, local, local_services.
- Meta: `execute_meta.py` when `META_ACCESS_TOKEN` is set (awareness, traffic, engagement, leads, app, sales). Test stage needs `testing_ad_account_id` — no default. Otherwise fill `Import Templates/AdsManagerTemplate_v2.3.xltx` → `launches/<slug>/meta_ads_manager_import.xlsx`. Delete test Meta campaigns with `delete_meta_test_write.py`.
- Create **paused**. Do not fill Campaign Brief Google Docs. Do not invent keywords, copy, geo, or a default CPC. Ask Mitchell for the default CPC in dollars every launch (Mitchell 2026-09-29). Ad group `cpc_bid` overrides it. Do not assume $1.
