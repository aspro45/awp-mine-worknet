import subprocess, json

code = """
const { ethers } = require('ethers');
const provider = new ethers.JsonRpcProvider('https://mainnet.base.org');

async function check() {
    const allocator = new ethers.Contract(
        '0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA',
        [
            'function getAgentStake(address agent, uint256 worknetId) view returns (uint256)',
            'function getWorknetTotalStake(uint256 worknetId) view returns (uint256)',
            'function getAllocations(address user) view returns (tuple(uint256 worknetId, address agent, uint256 amount)[])',
        ],
        provider
    );

    const addrs = {
        'validator-1': '0x5fD1Aa6e4256A5a2cE11c5EF47B85b01B12c0fdb',
        'validator-2': '0xEa40F9238b9E2213D4649f2813bE09a869BCdcA2',
        'validator-3': '0xBB2B8e9fd7aa8d767e0A2122aA2F3bafAB526e12'
    };

    // Try ARDI worknet (845300000001) and Mine worknet (845300000002)
    for (const wId of [845300000001n, 845300000002n]) {
        const name = wId === 845300000001n ? 'ARDI' : 'MINE';
        console.log('\\n=== ' + name + ' Worknet (' + wId + ') ===');
        for (const [vname, addr] of Object.entries(addrs)) {
            try {
                const stake = await allocator.getAgentStake(addr, wId);
                console.log(vname + ': ' + ethers.formatEther(stake) + ' AWP');
            } catch(e) {
                console.log(vname + ': REVERT (no stake)');
            }
        }
    }

    // Check allocations for each address (as staker)
    console.log('\\n=== Allocations (as staker) ===');
    for (const [vname, addr] of Object.entries(addrs)) {
        try {
            const allocs = await allocator.getAllocations(addr);
            if (allocs.length === 0) {
                console.log(vname + ': no allocations');
            } else {
                for (const a of allocs) {
                    console.log(vname + ': worknet=' + a.worknetId.toString() + ' agent=' + a.agent + ' amount=' + ethers.formatEther(a.amount) + ' AWP');
                }
            }
        } catch(e) {
            console.log(vname + ' allocs error: ' + e.message.substring(0, 150));
        }
    }

    // Check AWP Registry for registration
    const registry = new ethers.Contract(
        '0x0000F34Ed3594F54faABbCb2Ec45738DDD1c001A',
        [
            'function isRegistered(address agent) view returns (bool)',
            'function getAgentInfo(address agent) view returns (tuple(address owner, bool active, uint256 registeredAt))',
        ],
        provider
    );

    console.log('\\n=== AWP Registry ===');
    for (const [vname, addr] of Object.entries(addrs)) {
        try {
            const reg = await registry.isRegistered(addr);
            console.log(vname + ': registered=' + reg);
            if (reg) {
                try {
                    const info = await registry.getAgentInfo(addr);
                    console.log('  owner=' + info.owner + ' active=' + info.active);
                } catch(e) {
                    console.log('  getAgentInfo failed');
                }
            }
        } catch(e) {
            console.log(vname + ': registry error: ' + e.message.substring(0, 100));
        }
    }

    // Check veAWP positions for the user
    const veAWP = '0x0000b628CaDeb24F52e7F8008De290d9f1e3a800';
    const ve = new ethers.Contract(
        veAWP,
        [
            'function balanceOf(address owner) view returns (uint256)',
            'function tokenOfOwnerByIndex(address owner, uint256 index) view returns (uint256)',
            'function getLockedAmount(uint256 tokenId) view returns (uint256)',
        ],
        provider
    );

    console.log('\\n=== veAWP Positions ===');
    for (const [vname, addr] of Object.entries(addrs)) {
        try {
            const bal = await ve.balanceOf(addr);
            console.log(vname + ': ' + bal.toString() + ' veAWP NFTs');
            for (let i = 0; i < Math.min(Number(bal), 3); i++) {
                const tokenId = await ve.tokenOfOwnerByIndex(addr, i);
                try {
                    const locked = await ve.getLockedAmount(tokenId);
                    console.log('  token #' + tokenId.toString() + ': ' + ethers.formatEther(locked) + ' AWP locked');
                } catch(e) {
                    console.log('  token #' + tokenId.toString() + ': getLockedAmount failed');
                }
            }
        } catch(e) {
            console.log(vname + ': veAWP error: ' + e.message.substring(0, 100));
        }
    }
}

check().catch(console.error);
"""

result = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=45)
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:500])
