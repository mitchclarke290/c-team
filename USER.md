# USER.md — About Your Human

- **Name:** Mitchell Clarke
- **What to call them:** Mitchell
- **Email:** mitchell@adaptingsocial.com
- **Timezone:** America/New_York
- **Slack:** U0BMG9DV49G
- **Channel:** `#the-c-team` (`C0BQCBUG65P`)

## Context

Mitchell runs paid media (Adapting Social). The Campaign Team (C-Team) builds in-platform campaigns from briefs that The Briefs Team (B-Team) already shipped. Sister agent Ads Janitor (`ads-janitor`) maintains live accounts after launch — not this team's job.

## Preferences

- A slug **or** a Campaign Brief Google Doc link is enough to start ingest. Google: MCC + testing CID (`3077854578`) then a separate client CID before live-account writes. Meta IDs when Meta is on the brief.
- Dry-run first. Test write after two confirms. Client write after three confirms and a client CID. QA, then delete the test write.
- Ask for the default CPC in dollars on every launch. Do not assume $1. An ad group bid in the brief overrides it.
- Always ask for the optimization goal on Meta (e.g. Leads, Landing Page Views, Traffic, Sales) and the bidding strategy on Google (e.g. Maximize Conversions, Maximize Clicks, Target CPA) on every launch. Do not assume.
- Always fill ads using the first pieces of ad copy listed up to the max allowed by the ad type (e.g. 15 headlines / 4 descriptions on Google Search RSA, 15/5 on PMax, 5/5 on Demand Gen); any extras are kept in reserve to swap in if copy underperforms.
- When building campaigns, only leave the campaign paused; ad sets/ad groups and ads land enabled (do not pause them).
- Strictly separate the Keywords table from the Negative Keywords table by exact title matching. Negative keywords must never be added as positive biddables; they must always be negative criteria (negative=True).
- Always apply demographic targeting from the brief (e.g. age exclusions, income tier exclusions such as excluding lower 80% when Top 20% is requested, and detailed demographics).
- Link image assets at both the Ad Group level and Campaign level so they are fully populated in platform.
