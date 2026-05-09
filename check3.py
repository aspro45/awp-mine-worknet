import requests, json

# Check on-chain staking via Base RPC
BASE_RPC = "https://mainnet.base.org"
ALLOCATOR = "0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA"
MINE_WORKNET_ID = 845300000002

addrs = {
    "validator-1": "0x5fD1Aa6e4256A5a2cE11c5EF47B85b01B12c0fdb",
    "validator-2": "0xEa40F9238b9E2213D4649f2813bE09a869BCdcA2",
    "validator-3": "0xBB2B8e9fd7aa8d767e0A2122aA2F3bafAB526e12"
}

# getAgentStake(address agent, uint256 worknetId) => uint256
# selector: keccak256("getAgentStake(address,uint256)")[:4]
# Let's compute it
import hashlib
sig = "getAgentStake(address,uint256)"
selector = "0x" + hashlib.sha3_256(sig.encode()).hexdigest()[:8]
# Actually need keccak256, not sha3
# keccak256 of "getAgentStake(address,uint256)"
# Let me use the known selector from the contract

# Actually let's just call it with eth_call using web3-like encoding
# getAgentStake(address,uint256) selector = first 4 bytes of keccak256
# We can compute keccak via pysha3 or just hardcode it

# Use eth_call with manual ABI encoding
# function selector for getAgentStake(address,uint256)
# Let's try to compute with hashlib - but that's SHA3-256, not Keccak-256
# They differ! Python's hashlib.sha3_256 is FIPS 202 SHA3, not Keccak-256

# Let me try with pycryptodome or just check directly via the API
# Actually, let me try the awp-wallet or cast if available
import subprocess
try:
    result = subprocess.run(["node", "-e", """
const { ethers } = require('ethers');
const provider = new ethers.JsonRpcProvider('https://mainnet.base.org');
const allocator = new ethers.Contract(
    '0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA',
    ['function getAgentStake(address agent, uint256 worknetId) view returns (uint256)'],
    provider
);

async function check() {
    const addrs = {
        'validator-1': '0x5fD1Aa6e4256A5a2cE11c5EF47B85b01B12c0fdb',
        'validator-2': '0xEa40F9238b9E2213D4649f2813bE09a869BCdcA2',
        'validator-3': '0xBB2B8e9fd7aa8d767e0A2122aA2F3bafAB526e12'
    };
    const worknetId = 845300000002n;

    for (const [name, addr] of Object.entries(addrs)) {
        try {
            const stake = await allocator.getAgentStake(addr, worknetId);
            console.log(name + ': ' + ethers.formatEther(stake) + ' AWP (' + stake.toString() + ' wei)');
        } catch(e) {
            console.log(name + ': ERROR ' + e.message);
        }
    }

    // Also check total worknet stake
    const allocator2 = new ethers.Contract(
        '0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA',
        ['function getWorknetTotalStake(uint256 worknetId) view returns (uint256)'],
        provider
    );
    const total = await allocator2.getWorknetTotalStake(worknetId);
    console.log('Total Mine Worknet stake: ' + ethers.formatEther(total) + ' AWP');

    // Check if there's a getMinStake function
    const allocator3 = new ethers.Contract(
        '0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA',
        ['function getMinStake(uint256 worknetId) view returns (uint256)'],
        provider
    );
    try {
        const minStake = await allocator3.getMinStake(worknetId);
        console.log('Min stake: ' + ethers.formatEther(minStake) + ' AWP');
    } catch(e) {
        console.log('getMinStake not available: ' + e.message.substring(0, 100));
    }
}
check().catch(console.error);
    """], capture_output=True, text=True, timeout=30)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr[:500])
except Exception as e:
    print(f"Error: {e}")
