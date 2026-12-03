import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import build_client

client = build_client("5671434588")
ga_service = client.get_service("GoogleAdsService")
cid = "7784742160"

print("=== EXISTING CAMPAIGNS ===")
query = """
    SELECT campaign.id, campaign.name, campaign.status, campaign.advertising_channel_type,
           campaign.bidding_strategy_type, campaign_budget.amount_micros
    FROM campaign
    WHERE campaign.status != 'REMOVED'
"""
for row in ga_service.search(customer_id=cid, query=query):
    c = row.campaign
    b = row.campaign_budget
    budget_dollars = int(b.amount_micros) / 1000000.0
    print(f"  {c.id} | {c.name} | {c.status.name} | {c.advertising_channel_type.name} | {c.bidding_strategy_type.name} | ${budget_dollars:.2f}/day")

print("\n=== CONVERSION ACTIONS ===")
query2 = """
    SELECT conversion_action.id, conversion_action.name, conversion_action.type, conversion_action.status
    FROM conversion_action
    WHERE conversion_action.status = 'ENABLED'
"""
for row in ga_service.search(customer_id=cid, query=query2):
    ca = row.conversion_action
    print(f"  {ca.id} | {ca.name} | {ca.type_.name} | {ca.status.name}")

print("\n=== EXISTING ASSETS ===")
query3 = """
    SELECT asset.id, asset.name, asset.type
    FROM asset
    LIMIT 20
"""
for row in ga_service.search(customer_id=cid, query=query3):
    a = row.asset
    print(f"  Asset {a.id} | {a.name} | {a.type_.name}")
