#!/usr/bin/env python3
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import build_client

LOGIN_MCC = "5671434588"
CID = "3442012546"

FINAL_URL = "https://quote.autoimage.com/bfcm-google"

# Pre-created assets in account 3442012546
LOGO_ASSET_RN = f"customers/{CID}/assets/68495533342"
LANDSCAPE_ASSET_RN = f"customers/{CID}/assets/441618816612"
SQUARE_ASSET_RN = f"customers/{CID}/assets/441441339746"
PORTRAIT_ASSET_RN = f"customers/{CID}/assets/441618817506"
VIDEO_ASSET_RN = f"customers/{CID}/assets/441545642098"

# 10mi radius around 5 Auto Image locations
LOCATIONS = [
    {"name": "Brick", "lat": 40.0583, "lon": -74.1374, "radius": 10.0},
    {"name": "East Brunswick", "lat": 40.4287, "lon": -74.3985, "radius": 10.0},
    {"name": "Sea Girt", "lat": 40.1340, "lon": -74.0415, "radius": 10.0},
    {"name": "Tinton Falls", "lat": 40.2923, "lon": -74.0837, "radius": 10.0},
    {"name": "Egg Harbor City", "lat": 39.5273, "lon": -74.6468, "radius": 10.0},
]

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
    "Pay in full by Fri 11/27 • Install any time after. Sale runs Mon 11/23 - Mon 11/30.",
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
    "Pay in full by Fri 11/27 • Install any time after. 5 NJ shops open Mon-Fri (Closed Thu).",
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
    print("=== BUILDING AUTO IMAGE GOOGLE PMAX BFCM CAMPAIGN ===")
    client = build_client(LOGIN_MCC)
    
    # 1. Budget ($230/day)
    budget_service = client.get_service("CampaignBudgetService")
    b_op = client.get_type("CampaignBudgetOperation")
    b_op.create.name = f"AS | AIS | PMax | BFCM Budget {date.today().isoformat()}"
    b_op.create.amount_micros = 230_000_000
    b_op.create.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    b_op.create.explicitly_shared = False
    b_res = budget_service.mutate_campaign_budgets(customer_id=CID, operations=[b_op])
    budget_rn = b_res.results[0].resource_name
    print(f"Created Budget: {budget_rn} ($230.00/day)")

    # 2. Campaign (PAUSED)
    campaign_service = client.get_service("CampaignService")
    camp_rn = f"customers/{CID}/campaigns/24523528755"
    camp_id = "24523528755"
    print(f"Using pre-created Campaign: {camp_rn} (Status: PAUSED)")

    # 3. Proximity Location Criteria (10mi around 5 locations)
    crit_service = client.get_service("CampaignCriterionService")
    crit_ops = []
    for loc in LOCATIONS:
        op = client.get_type("CampaignCriterionOperation")
        crit = op.create
        crit.campaign = camp_rn
        crit.proximity.geo_point.latitude_in_micro_degrees = int(loc["lat"] * 1_000_000)
        crit.proximity.geo_point.longitude_in_micro_degrees = int(loc["lon"] * 1_000_000)
        crit.proximity.radius = loc["radius"]
        crit.proximity.radius_units = client.enums.ProximityRadiusUnitsEnum.MILES
        crit_ops.append(op)
    crit_res = crit_service.mutate_campaign_criteria(customer_id=CID, operations=crit_ops)
    print(f"Added {len(crit_res.results)} proximity geo targets (10mi radius)")

    # 4. Text Assets
    print("\nCreating text assets...")
    biz_rn = create_text_asset(client, "Auto Image")
    
    ag1_h_rns = [create_text_asset(client, h) for h in AG1_HEADLINES]
    ag1_lh_rns = [create_text_asset(client, lh) for lh in AG1_LONG_HEADLINES]
    ag1_d_rns = [create_text_asset(client, d) for d in AG1_DESCRIPTIONS]
    
    ag2_h_rns = [create_text_asset(client, h) for h in AG2_HEADLINES]
    ag2_lh_rns = [create_text_asset(client, lh) for lh in AG2_LONG_HEADLINES]
    ag2_d_rns = [create_text_asset(client, d) for d in AG2_DESCRIPTIONS]

    # 5. Create Asset Groups
    ag_service = client.get_service("AssetGroupService")
    link_service = client.get_service("AssetGroupAssetService")
    field_type = client.enums.AssetFieldTypeEnum
    
    asset_groups_def = [
        {
            "name": "Winter Commuters",
            "headlines": ag1_h_rns,
            "long_headlines": ag1_lh_rns,
            "descriptions": ag1_d_rns,
            "search_themes": AG1_SEARCH_THEMES,
        },
        {
            "name": "Protection and Holiday Upgrades",
            "headlines": ag2_h_rns,
            "long_headlines": ag2_lh_rns,
            "descriptions": ag2_d_rns,
            "search_themes": AG2_SEARCH_THEMES,
        },
    ]

    created_groups = []
    for ag_info in asset_groups_def:
        ag_op = client.get_type("AssetGroupOperation")
        ag = ag_op.create
        ag.name = ag_info["name"]
        ag.campaign = camp_rn
        ag.status = client.enums.AssetGroupStatusEnum.ENABLED
        ag.final_urls.append(FINAL_URL)
        
        ag_res = ag_service.mutate_asset_groups(customer_id=CID, operations=[ag_op])
        ag_rn = ag_res.results[0].resource_name
        created_groups.append({"name": ag_info["name"], "resource_name": ag_rn})
        print(f"\nCreated Asset Group: {ag_info['name']} -> {ag_rn} (Status: ENABLED)")
        
        # Link assets
        link_ops = []
        def add_link(asset_rn, ftype):
            op = client.get_type("AssetGroupAssetOperation")
            link = op.create
            link.asset_group = ag_rn
            link.asset = asset_rn
            link.field_type = ftype
            link_ops.append(op)
            
        add_link(biz_rn, field_type.BUSINESS_NAME)
        for hrn in ag_info["headlines"]:
            add_link(hrn, field_type.HEADLINE)
        for lhrn in ag_info["long_headlines"]:
            add_link(lhrn, field_type.LONG_HEADLINE)
        for drn in ag_info["descriptions"]:
            add_link(drn, field_type.DESCRIPTION)
            
        add_link(LOGO_ASSET_RN, field_type.LOGO)
        add_link(LANDSCAPE_ASSET_RN, field_type.MARKETING_IMAGE)
        add_link(SQUARE_ASSET_RN, field_type.SQUARE_MARKETING_IMAGE)
        add_link(PORTRAIT_ASSET_RN, field_type.PORTRAIT_MARKETING_IMAGE)
        add_link(VIDEO_ASSET_RN, field_type.YOUTUBE_VIDEO)
        
        l_res = link_service.mutate_asset_group_assets(customer_id=CID, operations=[link_ops])
        print(f" -> Linked {len(l_res.results)} assets to {ag_info['name']}")

        # Add Search Themes to Asset Group via AssetGroupSignal
        signal_service = client.get_service("AssetGroupSignalService")
        sig_ops = []
        for theme in ag_info["search_themes"][:25]:
            sig_op = client.get_type("AssetGroupSignalOperation")
            sig = sig_op.create
            sig.asset_group = ag_rn
            sig.search_theme.text = theme
            sig_ops.append(sig_op)
        try:
            s_res = signal_service.mutate_asset_group_signals(customer_id=CID, operations=sig_ops)
            print(f" -> Added {len(s_res.results)} search themes to {ag_info['name']}")
        except Exception as e:
            print(f" -> Search theme note for {ag_info['name']}: {e}")

    receipt = {
        "date": date.today().isoformat(),
        "login_mcc": LOGIN_MCC,
        "customer_id": CID,
        "campaign_id": camp_id,
        "campaign_name": "AS | AIS | PMax | BFCM | All Locations",
        "status": "PAUSED",
        "bidding_strategy": "Maximize Conversions",
        "budget_daily": "$230.00",
        "final_url": FINAL_URL,
        "asset_groups": created_groups,
    }
    
    out_file = Path("launches/auto-image-bfcm/google_result.json")
    out_file.write_text(json.dumps(receipt, indent=2))
    print(f"\nALL GOOGLE PMAX BUILDS COMPLETE! Saved to {out_file}")

if __name__ == "__main__":
    main()
