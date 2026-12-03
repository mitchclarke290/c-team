#!/usr/bin/env python3
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import build_client

LOGIN_MCC = "5671434588"
CID = "3442012546"
CAMP_ID = "24523528755"
CAMP_RN = f"customers/{CID}/campaigns/{CAMP_ID}"
FINAL_URL = "https://quote.autoimage.com/bfcm-google"

LOGO_ASSET_RN = f"customers/{CID}/assets/68495533342"
LANDSCAPE_ASSET_RN = f"customers/{CID}/assets/441618816612"
SQUARE_ASSET_RN = f"customers/{CID}/assets/441441339746"
PORTRAIT_ASSET_RN = f"customers/{CID}/assets/441618817506"
VIDEO_ASSET_RN = f"customers/{CID}/assets/441545642098"

# Asset Group 1: Winter Commuters
AG1_HEADLINES = [
    "Remote Start $299 Installed",
    "Black Friday Remote Start",
    "Warm Car Every Cold Morning",
    "Defrost Windshield Early",
    "Start Heat From Inside",
    "Step Into A Warm Car Daily",
    "Auto Image Black Friday",
    "Remote Start Special $299",
    "Pre-Warm Cabin Before Work",
    "5 NJ Shop Locations",
    "Pay By 11/27 Install Later",
    "Black Friday Sale Mon-Fri",
    "Factory Key Fob Integration",
    "Smartphone Remote Start",
    "Compustar Remote Starters",
]

AG1_LONG_HEADLINES = [
    "Black Friday Remote Start Deal: $299 Installed at Auto Image Across 5 NJ Locations",
    "Pre-Heat Your Cabin and Defrost Your Windshield from the Warmth of Your Kitchen",
    "Lock in $299 Remote Start by Friday November 27 and Schedule Installation Later",
    "Professional Remote Car Starter Installation in Brick, Sea Girt, and East Brunswick",
    "Beat Freezing New Jersey Winter Commutes With Reliable Compustar Remote Car Starters",
]

AG1_DESCRIPTIONS = [
    "Remote start $299 installed on most vehicles. Start heat and defrost from your kitchen.",
    "Pay in full by Fri 11/27 - Install any time after. Sale runs Mon 11/23 - Mon 11/30.",
    "Black Friday deals across 5 NJ shops: Brick, East Brunswick, Sea Girt, & Tinton Falls.",
    "Egg Harbor & Jersey Shore pro installers. Step into a warm vehicle every winter morning.",
    "Compustar and DroneMobile remote starters installed by Auto Image certified techs in NJ.",
]

AG1_SEARCH_THEMES = [
    "remote start installation deals black friday",
    "remote car starter installed near me",
    "compustar remote start installation new jersey",
    "car remote starter 299 installed deal",
    "remote starter installation brick nj",
    "remote start installation east brunswick nj",
    "remote starter installer tinton falls nj",
    "remote starter installation sea girt nj",
    "remote car starter installation egg harbor nj",
    "2 way remote start installation deals",
    "dronemobile smartphone remote start install",
    "push to start remote starter installation nj",
    "factory key fob remote start install 3x lock",
    "car remote starter winter deals new jersey",
    "compustar 1wg18 remote start install",
    "compustar pro r5 remote start installer",
    "winter car defrost remote starter installation",
    "remote start quote central south jersey",
    "professional remote starter installation ocean county",
    "mobile electronics remote starter monmouth county",
]

# Asset Group 2: Protection and Holiday Upgrades
AG2_HEADLINES = [
    "Black Friday Protection Sale",
    "PPF: $500 Off Full Body",
    "$200 Off Front End PPF",
    "20% Off Ceramic Window Tint",
    "10% Off Car Audio & Install",
    "10% Off Truck Accessories",
    "Protect Paint From Road Salt",
    "Stop Highway Rock Chips",
    "Heat & UV Rejection Tint",
    "Speakers, Subs & Head Units",
    "Running Boards & Bed Racks",
    "Pay By 11/27 Install Later",
    "5 Central & South NJ Shops",
    "Black Friday Deals Mon-Fri",
    "Auto Image Upgrade Deals",
]

AG2_LONG_HEADLINES = [
    "Save $500 on Full-Body PPF or $200 on Front-End Paint Protection Film This Black Friday",
    "Take 20% Off Ceramic Window Tint for Maximum Heat and UV Rejection Without Going Dark",
    "Enjoy 10% Off Car Audio and Truck Accessories Parts Plus Installation This Week in NJ",
    "Protect Your Paint from Winter Salt and Road Debris With Premium PPF at Auto Image",
    "Lock in Black Friday Pricing by Friday November 27 and Schedule Your Install Later",
]

AG2_DESCRIPTIONS = [
    "PPF: $500 off full body / $200 off front end. Clear film takes rock chips, not your paint.",
    "Ceramic tint 20% off regular price. Rejects heat and UV without having to go dark.",
    "Car audio & truck accessories 10% off parts and install. Better sound before the holidays.",
    "Pay in full by Fri 11/27 - Install any time after. 5 NJ shops open Mon-Fri (Closed Thu).",
    "Running boards, bed racks & grille guards installed right in Brick, Sea Girt & Brunswick.",
]

AG2_SEARCH_THEMES = [
    "paint protection film black friday specials",
    "ppf clear bra deals new jersey",
    "500 off full body ppf installation",
    "200 off front end clear bra deal",
    "clear bra paint protection film installer nj",
    "xpel prime clear bra installer new jersey",
    "full front paint protection film ocean county",
    "full vehicle ppf wrap installation monmouth county",
    "rock chip protection film installer middlesex county",
    "winter road salt paint protection film nj",
    "self healing paint protection film installation",
    "ceramic window tint black friday deals",
    "20 percent off ceramic window tint deal",
    "nano ceramic window tint installer new jersey",
    "heat uv rejection ceramic window tinting",
    "xpel ceramic window tint installer brick nj",
    "car window tinting east brunswick nj",
    "ceramic window tinting tinton falls nj",
    "window tinting sea girt nj",
    "ceramic window tint egg harbor city nj",
]

def create_text_asset(client, text: str) -> str:
    asset_service = client.get_service("AssetService")
    op = client.get_type("AssetOperation")
    op.create.text_asset.text = text
    return asset_service.mutate_assets(customer_id=CID, operations=[op]).results[0].resource_name

def main():
    print(f"=== ATOMICALLY CREATING ASSET GROUPS FOR PMAX CAMPAIGN {CAMP_ID} ===")
    client = build_client(LOGIN_MCC)
    gas = client.get_service("GoogleAdsService")
    signal_service = client.get_service("AssetGroupSignalService")
    field_type = client.enums.AssetFieldTypeEnum

    biz_rn = create_text_asset(client, "Auto Image")

    groups = [
        {
            "name": "Winter Commuters",
            "headlines": [create_text_asset(client, h) for h in AG1_HEADLINES],
            "long_headlines": [create_text_asset(client, lh) for lh in AG1_LONG_HEADLINES],
            "descriptions": [create_text_asset(client, d) for d in AG1_DESCRIPTIONS],
            "search_themes": AG1_SEARCH_THEMES,
        },
        {
            "name": "Protection and Holiday Upgrades",
            "headlines": [create_text_asset(client, h) for h in AG2_HEADLINES],
            "long_headlines": [create_text_asset(client, lh) for lh in AG2_LONG_HEADLINES],
            "descriptions": [create_text_asset(client, d) for d in AG2_DESCRIPTIONS],
            "search_themes": AG2_SEARCH_THEMES,
        },
    ]

    created_groups = []

    for idx, grp in enumerate(groups, start=1):
        temp_ag_rn = f"customers/{CID}/assetGroups/-{idx}"
        ops = []

        # 1. Asset Group create operation
        m_op = client.get_type("MutateOperation")
        ag = m_op.asset_group_operation.create
        ag.resource_name = temp_ag_rn
        ag.name = grp["name"]
        ag.campaign = CAMP_RN
        ag.status = client.enums.AssetGroupStatusEnum.ENABLED
        ag.final_urls.append(FINAL_URL)
        ops.append(m_op)

        def link(asset_rn, f_type):
            link_op = client.get_type("MutateOperation")
            row = link_op.asset_group_asset_operation.create
            row.asset_group = temp_ag_rn
            row.asset = asset_rn
            row.field_type = f_type
            ops.append(link_op)

        link(biz_rn, field_type.BUSINESS_NAME)
        for hrn in grp["headlines"]:
            link(hrn, field_type.HEADLINE)
        for lhrn in grp["long_headlines"]:
            link(lhrn, field_type.LONG_HEADLINE)
        for drn in grp["descriptions"]:
            link(drn, field_type.DESCRIPTION)

        link(LOGO_ASSET_RN, field_type.LOGO)
        link(LANDSCAPE_ASSET_RN, field_type.MARKETING_IMAGE)
        link(SQUARE_ASSET_RN, field_type.SQUARE_MARKETING_IMAGE)
        link(PORTRAIT_ASSET_RN, field_type.PORTRAIT_MARKETING_IMAGE)
        link(VIDEO_ASSET_RN, field_type.YOUTUBE_VIDEO)

        print(f"\nMutating atomic operations for '{grp['name']}' ({len(ops)} operations)...")
        res = gas.mutate(customer_id=CID, mutate_operations=ops)
        
        real_ag_rn = None
        for resp in res.mutate_operation_responses:
            if resp.asset_group_result and resp.asset_group_result.resource_name:
                real_ag_rn = resp.asset_group_result.resource_name
                break
                
        print(f" -> Successfully created Asset Group: '{grp['name']}' -> {real_ag_rn}")
        created_groups.append({"name": grp["name"], "resource_name": real_ag_rn})

        # Add Search Themes via AssetGroupSignal
        print(f"Adding search themes to {real_ag_rn}...")
        sig_ops = []
        for theme in grp["search_themes"][:25]:
            sig_op = client.get_type("AssetGroupSignalOperation")
            sig = sig_op.create
            sig.asset_group = real_ag_rn
            sig.search_theme.text = theme
            sig_ops.append(sig_op)
            
        try:
            s_res = signal_service.mutate_asset_group_signals(customer_id=CID, operations=sig_ops)
            print(f" -> Successfully added {len(s_res.results)} search themes to {grp['name']}")
        except Exception as e:
            print(f" -> Search theme signal notice: {e}")

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign_id": CAMP_ID,
        "campaign_name": "AS | AIS | PMax | BFCM | All Locations",
        "status": "PAUSED",
        "bidding_strategy": "Maximize Conversions",
        "budget_daily": "$230.00",
        "final_url": FINAL_URL,
        "asset_groups": created_groups,
    }

    out_file = Path("launches/auto-image-bfcm/google_result.json")
    out_file.write_text(json.dumps(receipt, indent=2))
    print(f"\nALL GOOGLE PMAX ASSET GROUPS CREATED! Saved to {out_file}")

if __name__ == "__main__":
    main()
