# launches/

One folder per client slug, written by C-Team.

```text
launches/<slug>/intake.json # source + account IDs (or blocked)
launches/<slug>/plan.json   # dry-run packet
launches/<slug>/plan.md     # echo-ready Slack text
launches/<slug>/result.json # filled only after a confirmed execute
```

Account ID schema: `_accounts.schema.json`. Do not store B-Team briefs here. Read them from `../b-team/briefs/<slug>/` or from the Doc URL on intake.
