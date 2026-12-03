# Higgins grouped Meta build state (2026-11-25 ~12:50)
- Meta act_1141826954733524, campaign 120255586746650416 (PAUSED), adsets HOME 120255586760700416, CONTR 120255586761980416. IG user 17841405873222514, page 338073153295599.
- Script: scripts/build_higgins_meta_grouped.py (resumable, skips ads by name). Log: /tmp/higgins_grouped3.log. Result file on finish: launches/higgins-bfcm-2026/meta_result_grouped.json
- Grouped ads created so far: Contractor Job Sites Graphic, Need A Dumpster Graphic, Need It Fast Graphic 120255586912300416, Central NJ Graphic 120255586914510416, On Time Graphic 120255586916470416, Video 2 Residential 15s 120255586927020416
- Remaining: Video 3 Residential 6s, Video 3 Commercial, Video 2 Commercial, Video 1 Residential 30s (single), Commercial Focus HO (single). Hit Meta rate limit code 17; script retries after 60s.
- Old ads still live from first pass: 'Holiday Home Cleanouts — Promo' 120255586761770416, 'Contractor Job Sites — Promo' 120255586762330416 (3 image sizes only, replace/pause after grouped ads verified).
- Not yet done vs brief: county geo (all NJ used), custom audiences, Google audience signal, real logo, end dates. Previously told Mitchell these gaps.

- UPDATE: also created Video 3 Residential 6s 120255586940710416, Video 3 Commercial 120255586958920416. Remaining: Video 2 Commercial, Video 1 Residential 30s, Commercial Focus HO. Then pause/remove old Promo ads.

- 12:31 status check; state file above is current. Old Promo ads 120255586761770416 and 120255586762330416 still to pause after grouped ads finish.

- 12:33 gentle-nexus run ended: creative error subcode 2446428 on a later video group (see /tmp/higgins_grouped3.log). Grouped ads done: 5 graphics + Video 2 Res 15s, Video 3 Res 6s, Video 3 Commercial. Remaining: Video 2 Commercial, Video 1 Res 30s, Commercial Focus HO. Old Promo ads 120255586761770416 / 120255586762330416 not yet paused.

## 12:41 state (for context reset)
- Request: (1) verify horizontal graphics landed; (2) add ALL 5 graphic designs (contractors, needdump, needfast, nj, ontime) to CONTRACTOR ad set 120255586761980416 as new ads, using CONTRACTOR copy (CON_TXT/CON_HL/CON_DS in scripts/build_higgins_meta_grouped.py) so copy matches rest of that ad set. Currently contractor adset only has Contractors graphic + videos; home adset 120255586760700416 has the other 4 graphics.
- Image slot rules used: vertical (9x16)=stories/reels; portrait (4x5)=fb feed + ig stream/explore; horizontal (1.91)=right_hand_column+search ONLY; square=default. Possible issue: horizontal only on right column/search.
- Ad names: 'Higgins BFCM — <Theme> — Graphic'. For contractor adset copies use name suffix ' (Contractor)' to avoid skip-by-name collision.
- IG user 17841405873222514, page 338073153295599, act_1141826954733524, CTA ORDER_NOW (SHOP_NOW fallback). Image files: launches/higgins-bfcm-2026/creatives/all/<theme>_<size>_promo.png sizes 1.91x1,1x1,4x5,9x16.
- Meta rate limit (code 17) active; retry 60s. pgrep -f is unreliable (matches itself); use ps -p PID.


- 12:44 NOTE: my verify scripts used wrong auth header (missing Bearer); use "Bearer "+tok. Rereading graphic creatives (/tmp/higgins_check_h.py).

- 12:50 FINDINGS: horizontal(1.91) rule = right_hand_column+search ONLY; feed uses 4x5; all 4 home graphics + contractor graphic have 4 images/4 rules. NOW building 4 contractor-copy graphic ads (needdump,needfast,nj,ontime) in CONTR_AS 120255586761980416 with CON copy, names suffixed (Contractor). Script /tmp/higgins_contractor_copies.py, result launches/higgins-bfcm-2026/meta_result_contractor_copies.json

- 12:55 contractor copies script pid 20582 running; result file meta_result_contractor_copies.json when done. Findings: horizontal rule=right_hand_column+search only (feed uses 4x5). All 5 graphics have 4 images/4 rules each.

- 13:00 still waiting on contractor copies script pid 20582 (result file meta_result_contractor_copies.json). Horizontal(1.91) slot = right_hand_column+search only; feed uses 4x5; all graphics verified 4 images/4 rules.

- 13:05 contractor copies: Need A Dumpster 120255587122380416, Need It Fast 120255587135170416 created (IN_PROCESS); Central NJ + On Time (Contractor) pending. Script pid 20582, result meta_result_contractor_copies.json.

- 13:10 contractor copies: 4 created (Need A Dumpster 120255587122380416, Need It Fast 120255587135170416, Central NJ 120255587145230416, On Time pending/verify). Done = meta_result_contractor_copies.json exists.

- 13:15 contractor copies: check meta_result_contractor_copies.json; ads Need A Dumpster 120255587122380416, Need It Fast 120255587135170416, Central NJ 120255587145230416, On Time pending. Horizontal slot=right_hand_column+search only (feed uses 4x5); all graphics 4 images/4 rules. Old Promo ads 120255586761770416/120255586762330416 still live. Open: county geo, audiences, Google signal/logo, end dates.
