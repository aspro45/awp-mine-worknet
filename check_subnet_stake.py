import requests, json

base = "https://api.awp.sh/v2"

# Test with various param names with positional or named
def call(method, params):
    r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":method,"params":params}, timeout=10)
    return r.json()

# Try positional array
addr = "0x5fD1Aa6e4256A5a2cE11c5EF47B85b01B12c0fdb"
SID = 845300000002

print("=== POSITIONAL ARRAY ===")
print("getAgentSubnetStake [addr, sid]:", json.dumps(call("staking.getAgentSubnetStake", [addr, SID]))[:300])
print("getAgentSubnetStake [addr, str]:", json.dumps(call("staking.getAgentSubnetStake", [addr, str(SID)]))[:300])
print("getAgentWorknetStake [addr, sid]:", json.dumps(call("staking.getAgentWorknetStake", [addr, SID]))[:300])

# Try other field names — maybe worknet uses different key
print("\n=== Check method via subnets.list (which works) ===")
r = call("subnets.list", {"limit": 3})
print(json.dumps(r.get("result"), indent=2)[:600])

# Now find a Mine subnet specifically
print("\n=== Check Mine via subnets.search ===")
r = call("subnets.search", {"query": "Mine"})
print(json.dumps(r.get("result"), indent=2)[:600])

# Try the methods with no params to see what params they want
print("\n=== Method introspection ===")
for method in ["staking.getAgentSubnetStake", "staking.getAgentWorknetStake", "subnets.getAgentInfo", "worknets.getAgentInfo"]:
    r = call(method, {})
    err = r.get("error", {})
    print(f"{method}: {err.get('message','OK')}")

# Also try with chainId
print("\n=== With chainId ===")
print(json.dumps(call("staking.getAgentSubnetStake", {"agent": addr, "subnetId": SID, "chainId": 8453}))[:300])
print(json.dumps(call("staking.getAgentWorknetStake", {"agent": addr, "worknetId": SID, "chainId": 8453}))[:300])

# Try worknetSerial (just the last digits)
print("\n=== worknet serial vs full ===")
print(json.dumps(call("staking.getAgentSubnetStake", {"agent": addr, "subnetId": 2}))[:300])
print(json.dumps(call("staking.getAgentSubnetStake", {"agent": addr, "subnetId": 2, "chainId": 8453}))[:300])
