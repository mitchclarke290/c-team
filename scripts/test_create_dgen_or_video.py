import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import build_client

client = build_client("5671434588")
cid = "7784742160"
camp_svc = client.get_service("CampaignService")
budget_svc = client.get_service("CampaignBudgetService")

# Create budget $13.33/day
b_op = client.get_type("CampaignBudgetOperation")
b_op.create.name = "AS | LP | Google | Demand Gen Budget"
b_op.create.amount_micros = 13_330_000 # $13.33/day
b_op.create.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
b_op.create.explicitly_shared = False
b_res = budget_svc.mutate_campaign_budgets(customer_id=cid, operations=[b_op])
b_rn = b_res.results[0].resource_name
print("Created Budget:", b_rn)

# Try Demand Gen
c_op = client.get_type("CampaignOperation")
c = c_op.create
c.name = "AS | LP | Google | Demand Gen | Core Services"
c.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.DEMAND_GEN
c.status = client.enums.CampaignStatusEnum.PAUSED
c.campaign_budget = b_rn
c.maximize_conversions = client.get_type("MaximizeConversions")
c.contains_eu_political_advertising = client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING

try:
    c_res = camp_svc.mutate_campaigns(customer_id=cid, operations=[c_op])
    print("Created Demand Gen Campaign SUCCESS:", c_res.results[0].resource_name)
except Exception as e:
    print("Failed creating Demand Gen:", e)
