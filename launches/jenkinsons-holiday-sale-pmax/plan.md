# Jenkinson's 2026 Holiday Sale — Google PMax dry-run

BLOCKED until bidding strategy, default CPC, and three Slack confirms.

Nothing has been written to Google Ads.

## Account

- MCC: `5671434588` (prod, same manager as the Nov 13 live build)
- Customer: `6650239393` (Jenkinson's, from the Nov 13 PMax receipt)
- Client-direct. No testing-CID write unless Mitchell asks for one.
- Campaigns land PAUSED. Asset groups land ENABLED.
- Business name: Jenkinson's Boardwalk (existing asset `149234011489`)
- Brand guidelines: off
- Landing page: https://jenkinsons.com/2026-holiday-sale/ (HTTP 200)
- Copy: Summer Savings, as written in the Holiday Sale doc

## Why two campaigns

PMax start dates are campaign-level. Asset groups cannot start on different days inside one campaign.

1. `AS | JBW | Google | PMax | Holiday Sale VIP` — start 2026-11-24 — asset group `VIP Voucher` — $40/day proposed
2. `AS | JBW | Google | PMax | Holiday Sale General` — start 2026-11-27 — asset group `General Sale` — $40/day proposed

$40/day is the Meta Holiday Sale budget, applied to each campaign. Confirm or replace before write.

Unpausing VIP serves immediately. Unpausing General Sale serves on Friday Nov 27 and not before, because of the start date.

## Geo

20-mile proximity around 300 Ocean Avenue, Point Pleasant Beach, NJ 08742. Both campaigns.

## Audience

One audience profile, `JBW | Holiday Sale | Combined`, attached to each asset group:

- New customer match list from `Jenkinsons_2022-2025_Customers_Deduplicated.csv` (4,327 emails)
- Existing site list `All Users of http://www.jenkinsons.com - GA4` (`8108552874`)

Local prospecting is the 20-mile proximity. PMax cannot put that radius inside the audience.

## Creative

VIP asset group uses only `creatives/vip_voucher`. General Sale uses only `creatives/general_sale`.

General Sale uses its 1:1 files, its 4:5 portraits, a 1.91:1 center crop of its square, and that square as the logo. VIP has no 1:1 file, so the square and the 1.91:1 are center crops of the VIP 4:5 art, and that square is the logo. Open All Year images stay off both groups.

Video cuts upload unlisted and attach to the VIP asset group after confirm. PMax video has to be a YouTube asset.

## Copy used (character-fit)

Doc headlines over 30 characters are shortened only enough to submit. Wording stays Summer Savings.

VIP headlines: `WIN a 2027 VIP Voucher!` / `Holiday Sale VIP Giveaway` / `Unwrap Summer Savings`

VIP long headline: `Our Holiday Sale is almost here, and we're giving YOU a chance to WIN a 2027 VIP Voucher!`

VIP descriptions: `Preview the Holiday Sale and enter for a chance to win.` / `Plus, we're giving away a 2027 VIP Voucher!`

General headlines: `Holiday Sale Starts Nov 27` / `Sneak Peek at Holiday Savings` / `Unwrap Summer Savings`

General long headline: `Unwrap Summer Savings! Jenkinson's Holiday Sale returns November 27 - December 31!`

General descriptions: `Preview our Holiday Sale deals before November 27.` / `Get a sneak peek at this year's deals before the sale begins!`

## Not in this write

No Ads Janitor cleanup. No brief-doc edits. No Winter Savings swap. No testing account unless requested.
