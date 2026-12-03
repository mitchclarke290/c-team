import json

plan = {
  "slug": "oi-tape",
  "source": {
    "kind": "brief_url",
    "brief_url": "https://docs.google.com/document/d/16y6FILGm0sjUvZuYIZbLq6cgfARwg1T0ZdCC8NHZAJM/edit?tab=t.o2uaeycolt1b"
  },
  "accounts": {
    "meta": {
      "ad_account_id": "act_773648308296772",
      "ad_account_source": "clients.json + Mitchell 2026-11-25",
      "page_id": "105882395604583",
      "instagram_user_id": "17841448971576110",
      "pixel_id": "986381040787950",
      "optimization_goal": "Purchases",
      "testing_ad_account_id": None,
      "test_stage": "skipped by Mitchell: write straight to client after confirmation"
    },
    "google_ads": {
      "default_cpc": 4.0,
      "notes": "Meta-only build; default CPC recorded per rule"
    }
  },
  "default_cpc": 4.0,
  "status": "paused",
  "campaigns": [
    {
      "platform": "meta",
      "name": "OI Tape | BFCM Sales",
      "objective": "OUTCOME_SALES",
      "optimization_goal": "Purchases",
      "daily_budget": 625.0,
      "budget_type": "CBO",
      "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
      "start": "2026-11-27T00:00:00-0500",
      "end": "2026-11-30T23:59:59-0500",
      "status": "PAUSED",
      "promoted_object": {
        "pixel_id": "986381040787950",
        "custom_event_type": "PURCHASE"
      },
      "ad_sets": [
        {
          "name": "Aesthetics & Anti-Aging Beauty",
          "gender": "female",
          "age": [25, 65],
          "geo": ["US"],
          "status": "ACTIVE",
          "landing_page": "https://oitape.com/",
          "optimization_goal": "OFFSITE_CONVERSIONS",
          "billing_event": "IMPRESSIONS",
          "destination_type": "WEBSITE",
          "promoted_object": {
            "pixel_id": "986381040787950",
            "custom_event_type": "PURCHASE"
          },
          "targeting": {
            "geo_locations": {"countries": ["US"]},
            "genders": [2],
            "age_min": 25,
            "age_max": 65,
            "targeting_automation": {"advantage_audience": 0}
          },
          "ads": [
            {
              "name": "OT_BlackFridaySale2 - Aesthetics",
              "asset": "OT_BlackFridaySale2.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_BlackFridaySale2.mp4",
              "status": "ACTIVE"
            },
            {
              "name": "OT_Bundles - Aesthetics",
              "asset": "OT_Bundles.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_Bundles.mp4",
              "status": "ACTIVE"
            }
          ]
        },
        {
          "name": "Snoring & Deep Sleep (Men / High-Doubt)",
          "gender": "male",
          "age": [25, 65],
          "geo": ["US"],
          "status": "ACTIVE",
          "landing_page": "https://oitape.com/",
          "optimization_goal": "OFFSITE_CONVERSIONS",
          "billing_event": "IMPRESSIONS",
          "destination_type": "WEBSITE",
          "promoted_object": {
            "pixel_id": "986381040787950",
            "custom_event_type": "PURCHASE"
          },
          "targeting": {
            "geo_locations": {"countries": ["US"]},
            "genders": [1],
            "age_min": 25,
            "age_max": 65,
            "targeting_automation": {"advantage_audience": 0}
          },
          "ads": [
            {
              "name": "OT_BlackFridaySale2 - Snoring",
              "asset": "OT_BlackFridaySale2.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_BlackFridaySale2.mp4",
              "status": "ACTIVE"
            },
            {
              "name": "OT_Bundles - Snoring",
              "asset": "OT_Bundles.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_Bundles.mp4",
              "status": "ACTIVE"
            }
          ]
        },
        {
          "name": "Family Sleep & Pediatric Jaw Development",
          "gender": "all",
          "age": [25, 54],
          "geo": ["US"],
          "status": "ACTIVE",
          "landing_page": "https://oitape.com/",
          "optimization_goal": "OFFSITE_CONVERSIONS",
          "billing_event": "IMPRESSIONS",
          "destination_type": "WEBSITE",
          "promoted_object": {
            "pixel_id": "986381040787950",
            "custom_event_type": "PURCHASE"
          },
          "targeting": {
            "geo_locations": {"countries": ["US"]},
            "age_min": 25,
            "age_max": 54,
            "targeting_automation": {"advantage_audience": 0}
          },
          "ads": [
            {
              "name": "OT_BlackFridaySale2 - Family Sleep",
              "asset": "OT_BlackFridaySale2.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_BlackFridaySale2.mp4",
              "status": "ACTIVE"
            },
            {
              "name": "OT_Bundles - Family Sleep",
              "asset": "OT_Bundles.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_Bundles.mp4",
              "status": "ACTIVE"
            }
          ]
        },
        {
          "name": "Meta Retargeting (All Website Visitors & Engagers)",
          "gender": "all",
          "age": [18, 65],
          "geo": ["US"],
          "status": "ACTIVE",
          "landing_page": "https://oitape.com/",
          "optimization_goal": "OFFSITE_CONVERSIONS",
          "billing_event": "IMPRESSIONS",
          "destination_type": "WEBSITE",
          "promoted_object": {
            "pixel_id": "986381040787950",
            "custom_event_type": "PURCHASE"
          },
          "targeting": {
            "geo_locations": {"countries": ["US"]},
            "age_min": 18,
            "age_max": 65,
            "custom_audiences": [
              {"id": "120240886733230242", "name": "All website visitors 180d"},
              {"id": "120240886822070242", "name": "FB 180 days"},
              {"id": "120240886754850242", "name": "IG 180 days"}
            ],
            "targeting_automation": {"advantage_audience": 0}
          },
          "ads": [
            {
              "name": "OT_BlackFridaySale2 - Retargeting",
              "asset": "OT_BlackFridaySale2.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_BlackFridaySale2.mp4",
              "status": "ACTIVE"
            },
            {
              "name": "OT_Bundles - Retargeting",
              "asset": "OT_Bundles.mp4",
              "path": "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_Bundles.mp4",
              "status": "ACTIVE"
            }
          ]
        }
      ]
    }
  ],
  "copy_matrix": {
    "landing_page": "https://oitape.com/",
    "call_to_action": "SHOP_NOW",
    "primary_texts": [
      "Ready to upgrade your nightly sleep? Get 30% off OI Tape sitewide during our Black Friday event. Our medical-grade silicone adhesive provides a secure lip seal that peels off gently in the morning without pulling facial hair or leaving sticky residue. Experience effortless nasal breathing tonight.",
      "Still waking up with a parched mouth and restless sleep? OI Tape gently encourages natural nasal breathing all night long to eliminate mouth snoring. Enjoy 30% off sitewide this Black Friday and discover deeper, truly restorative REM rest with pain-free silicone removal.",
      "Tired of mouth tapes that rip your lips or pull your beard? OI Tape uses biocompatible medical-grade silicone that releases painlessly without irritating sensitive skin. Claim 30% off during our Black Friday and Cyber Monday sale to lock in your best sleep of the year.",
      "Support your natural jawline and wake up refreshed without dry mouth wrinkles or morning puffiness. OI Tape trains optimal tongue posture and continuous nasal breathing while you rest. Save 30% sitewide now during our biggest Black Friday and Cyber Monday event.",
      "Our biggest sale of the season is live! Take 30% off all OI Tape multi-month bundles this Black Friday weekend. Medical-grade silicone adhesive holds firm all night and releases cleanly at dawn with zero residue. Claim your discount before Cyber Monday ends."
    ],
    "headlines": [
      "Black Friday: 30% Off OI Tape",
      "Pain-Free Silicone Sleep Tape",
      "Stop Mouth Snoring Tonight",
      "Gentle Hold, No Beard Pull",
      "Wake Up Refreshed & Rested"
    ],
    "descriptions": [
      "30% off our biggest sale of year.",
      "Gentle silicone adhesive strips.",
      "Pain-free removal every morning.",
      "Promotes natural nasal breathing.",
      "Beard-safe with zero residue."
    ]
  },
  "creative_assets": [
    "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_BlackFridaySale2.mp4",
    "/Users/mitchellclarke/Documents/Pro Assets/OI Tape/OT_Bundles.mp4"
  ]
}

with open("launches/oi-tape/plan.json", "w") as f:
    json.dump(plan, f, indent=2)

print("Updated plan.json successfully")
