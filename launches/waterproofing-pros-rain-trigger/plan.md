# Waterproofing Pros rain-trigger — test stage

BLOCKED — Google images and Meta creative are incoming. No Ads write.

- Brief: `../b-team/clients/waterproofing-pros/briefs/rain-trigger/brief.json`
- MCC: `5671434588`
- Testing customer ID: `3077854578`
- Meta testing ad account: `294258061721023`
- Page ID: `365016953351660`
- Pixel ID: `1276611830111258`
- Default CPC: $10
- Status: PAUSED
- Client customer ID: *not this stage* (live Google CID `1173238911` stays off this write)

## Google

- PMax `Rain | PMax` — $164.38/day (Better tier from the brief)
- Asset group `Reactive Storm-Triggered Homeowners | Rain`
- Landing page https://thewaterproofingpros.com/
- Copy used: first 15 of 20 headlines, first 5 of 7 long headlines, first 5 of 7 descriptions. The rest is reserve.
- YouTube: `uxQJJCX1ZxU`, `SMu9bfsRkJw`
- 50 search themes, 100 negatives
- Geo: 105 five-mile circles from towns.json. Staten Island left out. Presence only.

## Meta

- `Rain | Website Leads` — $16.44/day
- Ad set `Reactive Storm-Triggered Homeowners`, ages 35–65, CTA Contact us, event LEAD
- 7 ads, index-paired, no images yet
- Geo: the same 105 five-mile circles. No country-wide target.

## Blockers

- Google images are incoming. PMax still needs images.marketing, images.square, and images.logo before a confirmed write.
- Meta creative is incoming. Each ad still needs image_path or image_hash.
- Two Slack confirms are still required before either test write.
- Proximity is the full towns.json universe except Staten Island, 5 miles, Presence. The rain script replaces these with wet towns when it runs. This packet does not run that script.
- Meta custom_event_type is LEAD because the brief names website leads and does not name a pixel event.
- Page ID is 365016953351660 and pixel ID is 1276611830111258, in the order asked. Swap them if that pairing is backwards.
