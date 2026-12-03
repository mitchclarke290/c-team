import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gads_client import build_client

client = build_client("5671434588")
cid = "7784742160"
agc_svc = client.get_service("AdGroupCriterionService")
ag_rn = "customers/7784742160/adGroups/202673952472"

# Test adding "addiction interventionist near me" with exemption
op = client.get_type("AdGroupCriterionOperation")
crit = op.create
crit.ad_group = ag_rn
crit.keyword.text = "addiction interventionist near me"
crit.keyword.match_type = client.enums.KeywordMatchTypeEnum.PHRASE

key = client.get_type("PolicyViolationKey")
key.policy_name = "ADDICTION_SERVICES"
key.violating_text = "addiction interventionist near me"
op.exempt_policy_violation_keys.append(key)

try:
    res = agc_svc.mutate_ad_group_criteria(customer_id=cid, operations=[op])
    print("Keyword creation with exemption SUCCESS:", res.results[0].resource_name)
    # clean it up
    del_op = client.get_type("AdGroupCriterionOperation")
    del_op.remove = res.results[0].resource_name
    agc_svc.mutate_ad_group_criteria(customer_id=cid, operations=[del_op])
    print("Cleaned up test keyword.")
except Exception as e:
    print("Failed with exemption:", e)
