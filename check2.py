import requests, json

base = "https://api.awp.sh/v2"

# Test with a known address - the Mine Worknet owner
owner = "0x61f73d4f5fd574db95226a618fe5dd787333ab81"
our = "0x5fD1Aa6e4256A5a2cE11c5EF47B85b01B12c0fdb"

print(f"Owner addr len: {len(owner)}, ours: {len(our)}")

# Test owner address
r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":"agents.getDetail","params":{"agentAddress": owner}}, timeout=10)
print(f"Owner agent: {json.dumps(r.json())[:500]}")

# Test our address
r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":"agents.getDetail","params":{"agentAddress": our}}, timeout=10)
print(f"Our agent: {json.dumps(r.json())[:500]}")

# Test health
r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":"health.check","params":{}}, timeout=10)
print(f"Health: {json.dumps(r.json())[:500]}")

# Detailed health
r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":"health.detailed","params":{}}, timeout=10)
print(f"Health detailed: {json.dumps(r.json(), indent=2)[:1000]}")

# Check address registration
r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":"address.check","params":{"address": our}}, timeout=10)
print(f"Address check: {json.dumps(r.json(), indent=2)[:800]}")

# Global stats
r = requests.post(base, json={"jsonrpc":"2.0","id":1,"method":"stats.global","params":{}}, timeout=10)
print(f"Global stats: {json.dumps(r.json(), indent=2)[:1000]}")
