# Espresso Mio flight 1 — test stage

BLOCKED — missing account IDs, default CPC, confirmed geo, and assets. No Ads write.

- Brief: `/Users/mitchellclarke/.openclaw/workspaces/b-team/clients/espresso-mio/briefs/flight-1/brief.json`
- Doc: https://docs.google.com/document/d/1f4u-N5G1RibWMlJj5485nWGQEJ7R7JSxZGC0rMNB4nU/edit?usp=sharing
- Tier used: Better on the Campaign Brief $1,000–$2,000 table ($1,500/month). Good and Best, and the $2,000–$10,000 expansion table, are not in this packet.
- Daily budget = monthly line / 30.4, rounded to cents.
- MCC: `5671434588` (standing practice manager for testing CID `3077854578`)
- Testing customer ID: `3077854578`
- Meta testing ad account: `294258061721023`
- Default CPC: *ask*
- Client customer ID: *ask; do not use the testing CID*
- Status: PAUSED

## Google

- Search `Espresso Mio | Search | Independent Cafe Operators & Founders | Preventative Maintenance` — $3.16/day from $96/month — 40 keywords, 20 headlines, 6 descriptions — https://espressomio.co/maintenance/
- Search `Espresso Mio | Search | Independent Cafe Operators & Founders | Emergency Repair` — $4.74/day from $144/month — 40 keywords, 20 headlines, 6 descriptions — https://espressomio.co/emergency-service/
- Search `Espresso Mio | Search | Commercial & Facility Coffee Managers | Preventative Maintenance` — $3.16/day from $96/month — 40 keywords, 20 headlines, 6 descriptions — https://espressomio.co/maintenance/
- Search `Espresso Mio | Search | Commercial & Facility Coffee Managers | Emergency Repair` — $4.74/day from $144/month — 40 keywords, 20 headlines, 6 descriptions — https://espressomio.co/emergency-service/
- PMax `Espresso Mio | PMax | Independent Cafe Operators & Founders | Your Business` — $5.92/day from $180/month — 20 headlines, 7 long headlines, 7 descriptions — https://espressomio.co/cafe-restaurant-coffee-equipment-espresso-service/
- PMax `Espresso Mio | PMax | Commercial & Facility Coffee Managers | Your Business` — $5.92/day from $180/month — 20 headlines, 7 long headlines, 7 descriptions — https://espressomio.co/office-corporate-coffee-services-nj-ny-pa-ct-ma/
- Demand Gen `Espresso Mio | Demand Gen | ABM — California Cold Co` — $6.91/day from $210/month — 20 headlines, 7 descriptions — https://espressomio.co/cafe-restaurant-coffee-equipment-espresso-service/

## Meta

- `Independent Cafe Operators & Founders` — $1.97/day from $60/month — 7 index-paired ads — https://espressomio.co/cafe-restaurant-coffee-equipment-espresso-service/
- `Commercial & Facility Coffee Managers` — $1.97/day from $60/month — 7 index-paired ads — https://espressomio.co/office-corporate-coffee-services-nj-ny-pa-ct-ma/
- `ABM — California Cold Co` — $0.99/day from $30/month — 7 index-paired ads — https://espressomio.co/cafe-restaurant-coffee-equipment-espresso-service/

## Not in this build

- LinkedIn (on the brief).
- YouTube (off on the brief).
- Janitor cleanup, Doc fill, enabling.

## Blockers

- default_cpc — ask Mitchell. Brief CPC figures are benchmark forecasts, not a bid.
- Google MCC — plan uses standing practice MCC 5671434588 for testing CID 3077854578. Correct it if this test should sit under another manager.
- geo_target_constant_ids — brief geo is labels only and geo_needs_confirmation is true. No criterion IDs invented.
- Meta countries — same pending service-area list. Not defaulted to US.
- Search RSA counts are 20 headlines and 6 descriptions. Google max is 15 and 4. None dropped.
- PMax counts are 20 headlines, 7 long headlines, 7 descriptions. Google max is 15, 5, and 5. None dropped.
- Demand Gen counts are 20 headlines and 7 descriptions. Google max is 5 and 5. None dropped.
- PMax and Demand Gen have no image files or asset resource names.
- PMax search themes are stored on the asset group and are not attached by the writer.
- Meta Page ID, pixel ID, and custom_event_type are not in the brief.
- Meta ads are index-paired (primary i with headline i and description i). No image_path or image_hash.
- LinkedIn is on the brief and is not built. YouTube is off.
- Client CID is still TBD. This packet is the testing stage only.
