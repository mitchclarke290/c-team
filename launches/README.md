# launches/

One folder per client slug, written by C-Team.

```text
launches/<slug>/intake.json
launches/<slug>/plan.json
launches/<slug>/plan.md
launches/<slug>/meta_ads_manager_import.xlsx  # Meta, when on the brief
launches/<slug>/test_result.json              # after testing-CID execute
launches/<slug>/result.json                   # after client execute
```

Account ID schema: `_accounts.schema.json`. Do not store B-Team briefs here. Read them from `../b-team/briefs/<slug>/` or from the Doc URL on intake.
