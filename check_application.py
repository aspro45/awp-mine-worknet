import sys
sys.path.insert(0, "/app/mine-skill/scripts")
sys.path.insert(0, "/app/mine-skill/lib")
sys.path.insert(0, "/app/mine-skill")

from pk_signer import PrivateKeySigner
from platform_client import PlatformClient
import os, json

pk = os.environ["VALIDATOR_PRIVATE_KEY"]
addr = os.environ["VALIDATOR_ADDRESS"]
print(f"Address: {addr}")

signer = PrivateKeySigner(pk)
client = PlatformClient(
    base_url="https://api.minework.net",
    token="unused",
    signer=signer,
)

# Check current application
print("\n=== Checking validator application ===")
try:
    if hasattr(client, "get_my_validator_application"):
        app = client.get_my_validator_application()
        print("Application:", json.dumps(app, indent=2))
    else:
        print("No get_my_validator_application method")
        # Direct call
        result = client._request("GET", "/api/iam/v1/validator-applications/me", None)
        print("Direct call result:", json.dumps(result, indent=2))
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    if hasattr(e, "code"):
        print(f"  Code: {e.code}")
    if hasattr(e, "category"):
        print(f"  Category: {e.category}")
    if hasattr(e, "body"):
        print(f"  Body: {e.body}")
