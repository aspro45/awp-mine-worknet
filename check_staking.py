import requests, json

base = "https://api.awp.sh/v2"
addr1 = "0x5fd1aa6e4256a5a2ce11c5ef47b85b01b12c0fdb"
addr2 = "0xea40f9238b9e2213d4649f2813be09a869bcdca2"
addr3 = "0xbb2b8e9fd7aa8d767e0a2122aa2f3bafab526e12"

def rpc(method, params):
    r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":method,"params":params}, timeout=15)
    return r.json()

print("=== Agent Details ===")
for addr in [addr1, addr2, addr3]:
    res = rpc("agents.getDetail", {"agentAddress": addr})
    print(f"{addr[:10]}: {json.dumps(res.get('result', res.get('error',{})), indent=2)[:500]}")

print("\n=== Agent Worknets ===")
for addr in [addr1, addr2, addr3]:
    res = rpc("staking.getAgentWorknets", {"agentAddress": addr})
    print(f"{addr[:10]}: {json.dumps(res.get('result', res.get('error',{})))[:500]}")

print("\n=== Mine Worknet Details ===")
res = rpc("worknets.get", {"worknetId": "845300000002"})
print(json.dumps(res.get('result', res.get('error',{})), indent=2)[:1000])

print("\n=== Top Agents in Mine Worknet ===")
res = rpc("worknets.listAgents", {"worknetId": "845300000002", "limit": 5})
print(json.dumps(res.get('result', res.get('error',{})), indent=2)[:1500])

print("\n=== Agent Worknet Stake ===")
for addr in [addr1, addr2, addr3]:
    res = rpc("staking.getAgentWorknetStake", {"agentAddress": addr, "worknetId": "845300000002"})
    print(f"{addr[:10]}: {json.dumps(res.get('result', res.get('error',{})))[:500]}")

print("\n=== Worknet Total Stake ===")
res = rpc("staking.getWorknetTotalStake", {"worknetId": "845300000002"})
print(json.dumps(res.get('result', res.get('error',{})), indent=2)[:500])
