content = """# OI Tape — Meta Launch Plan (Dry-Run)

- **Client:** OI Tape
- **Platform:** Meta Only
- **Target Ad Account:** `act_773648308296772` (oitape)
- **Status:** **PAUSED** parent campaign, **ACTIVE** child ad sets and ads
- **Run Dates:** 11/27/2026 – 11/30/2026 (Black Friday → Cyber Monday)
- **Budget:** $625.00/day ($2,500.00 lifetime total across 4 days)
- **Optimization Goal:** Purchases (`OUTCOME_SALES` / `OFFSITE_CONVERSIONS`)
- **Pixel:** `986381040787950` (OI Tape Pixel)
- **Facebook Page:** `105882395604583`
- **Instagram Account:** `17841448971576110`
- **Default CPC Recorded:** $4.00
- **Creative Assets:**
  - `OT_BlackFridaySale2.mp4` (1080x1920 vertical video)
  - `OT_Bundles.mp4` (1080x1920 vertical video)
- **Destination URL:** `https://oitape.com/`

---

## Campaign & Ad Set Structure

### Campaign: `OI Tape | BFCM Sales`
- **Objective:** `OUTCOME_SALES`
- **Budget Strategy:** CBO (`$625.00/day`, `LOWEST_COST_WITHOUT_CAP`)
- **Status:** `PAUSED`

#### Ad Set 1: `Aesthetics & Anti-Aging Beauty`
- **Optimization:** OFFSITE_CONVERSIONS (Purchase)
- **Targeting:** Women 25–65+, United States
- **Status:** `ACTIVE`
- **Ads (2):** `OT_BlackFridaySale2 - Aesthetics`, `OT_Bundles - Aesthetics`

#### Ad Set 2: `Snoring & Deep Sleep (Men / High-Doubt)`
- **Optimization:** OFFSITE_CONVERSIONS (Purchase)
- **Targeting:** Men 25–65+, United States
- **Status:** `ACTIVE`
- **Ads (2):** `OT_BlackFridaySale2 - Snoring`, `OT_Bundles - Snoring`

#### Ad Set 3: `Family Sleep & Pediatric Jaw Development`
- **Optimization:** OFFSITE_CONVERSIONS (Purchase)
- **Targeting:** All 25–54, United States
- **Status:** `ACTIVE`
- **Ads (2):** `OT_BlackFridaySale2 - Family Sleep`, `OT_Bundles - Family Sleep`

#### Ad Set 4: `Meta Retargeting (All Website Visitors & Engagers)`
- **Optimization:** OFFSITE_CONVERSIONS (Purchase)
- **Targeting:** All 18–65+, United States
- **Audiences Mapped:**
  - `All website visitors 180d` (`120240886733230242`)
  - `FB 180 days` (`120240886822070242`)
  - `IG 180 days` (`120240886754850242`)
- **Status:** `ACTIVE`
- **Ads (2):** `OT_BlackFridaySale2 - Retargeting`, `OT_Bundles - Retargeting`
"""

with open("launches/oi-tape/plan.md", "w") as f:
    f.write(content)

print("Updated plan.md successfully")
