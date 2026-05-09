import sys
sys.path.insert(0, "/app/mine-skill/scripts")
sys.path.insert(0, "/app/mine-skill/lib")
sys.path.insert(0, "/app/mine-skill")

from pk_signer import PrivateKeySigner
from platform_client import PlatformClient
import os, json

pk = os.environ["VALIDATOR_PRIVATE_KEY"]
addr = os.environ["VALIDATOR_ADDRESS"]
print(f"Address: {addr}\n")

signer = PrivateKeySigner(pk)
client = PlatformClient(base_url="https://api.minework.net", token="unused", signer=signer)

# 1. GET /iam/v1/me
print("=== /iam/v1/me ===")
try:
    me = client.get_me()
    print(json.dumps(me, indent=2))
except Exception as e:
    print(f"Error: {e}")

# 2. Send heartbeat
print("\n=== heartbeat ===")
try:
    hb = client.send_unified_heartbeat(client_name="validator-1")
    print(json.dumps(hb, indent=2))
except Exception as e:
    print(f"Error: {e}")

# 3. Try claiming evaluation task directly
print("\n=== claim_evaluation_task ===")
try:
    task = client.claim_evaluation_task()
    print(json.dumps(task, indent=2) if task else "None (no task)")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")

# 4. Validator application
print("\n=== validator application ===")
try:
    app = client.get_my_validator_application()
    print(json.dumps(app, indent=2))
except Exception as e:
    print(f"Error: {e}")
