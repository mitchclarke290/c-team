# scripts/

C-Team Ads helpers. Dry-run unless `--confirm`. Do not call Ads Janitor scripts.

| Script | What |
| --- | --- |
| `probe_customer.py` | Read-only GAQL probe with `login_customer_id` |
| `execute_plan.py` | Google creates from `plan.json` (search, display, shopping, video, pmax, dgen, app, hotel, travel). `--stage test` forces CID `3077854578`. `--stage client` refuses that CID |
| `execute_meta.py` | Paused Meta creates (awareness, traffic, engagement, leads, app, sales). Needs `META_ACCESS_TOKEN` to confirm. Test stage needs `testing_ad_account_id` |
| `delete_test_write.py` | Removes campaigns listed in `test_result.json` (test CID only) |
| `delete_meta_test_write.py` | Removes campaigns listed in `meta_test_result.json` (that testing ad account only) |
| `fill_meta_ads_manager_import.py` | Fills `Import Templates/AdsManagerTemplate_v2.3.xltx` from `brief.json` when the Meta token is not available |

Venv: `~/.openclaw/workspaces/c-team/.venv` (`scripts/requirements.txt`).

Create **paused**. Google mutates the types listed above; smart, local, and Local Services are refused. Meta API writes run only when `META_ACCESS_TOKEN` is set; otherwise use the spreadsheet.
