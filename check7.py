import subprocess

code = """
const { ethers } = require('ethers');
const provider = new ethers.JsonRpcProvider('https://mainnet.base.org');

async function check() {
    const allocator = new ethers.Contract(
        '0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA',
        [
            'function getAgentStake(address user, address agent, uint256 worknetId) view returns (uint256)',
            'function getAgentWorknets(address user, address agent) view returns (uint256[])',
            'function userTotalAllocated(address) view returns (uint256)',
            'function worknetTotalStake(uint256) view returns (uint256)',
        ],
        provider
    );

    const addrs = {
        'validator-1': '0x5fD1Aa6e4256A5a2cE11c5EF47B85b01B12c0fdb',
        'validator-2': '0xEa40F9238b9E2213D4649f2813bE09a869BCdcA2',
        'validator-3': '0xBB2B8e9fd7aa8d767e0A2122aA2F3bafAB526e12'
    };
    const MINE = 845300000002n;
    const ARDI = 845300000001n;

    // First check: agent self-staked (user=agent)
    console.log('=== Agent Self-Stake (user=agent) on Mine Worknet ===');
    for (const [name, addr] of Object.entries(addrs)) {
        try {
            const stake = await allocator.getAgentStake(addr, addr, MINE);
            console.log(name + ': ' + ethers.formatEther(stake) + ' AWP');
        } catch(e) {
            console.log(name + ': REVERT');
        }
    }

    // Check cross-staking: each validator staked on the others
    console.log('\\n=== Cross-Stake Check (Mine Worknet) ===');
    for (const [stakerName, stakerAddr] of Object.entries(addrs)) {
        for (const [agentName, agentAddr] of Object.entries(addrs)) {
            try {
                const stake = await allocator.getAgentStake(stakerAddr, agentAddr, MINE);
                if (stake > 0n) {
                    console.log(stakerName + ' -> ' + agentName + ': ' + ethers.formatEther(stake) + ' AWP');
                }
            } catch(e) {}
        }
    }

    // Check userTotalAllocated
    console.log('\\n=== Total Allocated per User ===');
    for (const [name, addr] of Object.entries(addrs)) {
        try {
            const total = await allocator.userTotalAllocated(addr);
            console.log(name + ': ' + ethers.formatEther(total) + ' AWP total allocated');
        } catch(e) {
            console.log(name + ': REVERT');
        }
    }

    // Check worknets per agent
    console.log('\\n=== Agent Worknets ===');
    for (const [name, addr] of Object.entries(addrs)) {
        try {
            const worknets = await allocator.getAgentWorknets(addr, addr);
            console.log(name + ' self-worknets: ' + worknets.map(w => w.toString()));
        } catch(e) {
            console.log(name + ': REVERT');
        }
    }

    // Total worknet stake
    console.log('\\n=== Worknet Total Stake ===');
    try {
        const total = await allocator.worknetTotalStake(MINE);
        console.log('Mine Worknet total: ' + ethers.formatEther(total) + ' AWP');
    } catch(e) {
        console.log('REVERT');
    }
    try {
        const total = await allocator.worknetTotalStake(ARDI);
        console.log('ARDI Worknet total: ' + ethers.formatEther(total) + ' AWP');
    } catch(e) {
        console.log('REVERT');
    }

    // Check ARDI stake too
    console.log('\\n=== Self-Stake on ARDI Worknet ===');
    for (const [name, addr] of Object.entries(addrs)) {
        try {
            const stake = await allocator.getAgentStake(addr, addr, ARDI);
            console.log(name + ': ' + ethers.formatEther(stake) + ' AWP');
        } catch(e) {
            console.log(name + ': REVERT');
        }
    }
}

check().catch(console.error);
"""

result = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=45)
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:500])
