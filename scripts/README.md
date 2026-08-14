# scripts/

Write helpers for in-platform creates. **None yet.** Until they exist, C-Team stops at `launches/<slug>/plan.md`.

When added:

- Dry-run unless `--confirm`
- Test account `6066113101` / MCC `8423405897` unless config says otherwise
- Create paused
- Do not call Ads Janitor's `apply_changes.py` or `create_test_campaign.py`
