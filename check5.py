import subprocess

# Check the reallocate transaction for 0xBB2B
code = """
const { ethers } = require('ethers');
const provider = new ethers.JsonRpcProvider('https://mainnet.base.org');

async function check() {
    // Check the reallocate TX
    const tx = await provider.getTransactionReceipt('0xe960287c434ccbe2fecdc80aa6c64f7df7876ee33c48c24af97d2b66932f7f31');
    if (tx) {
        console.log('Reallocate TX status:', tx.status === 1 ? 'SUCCESS' : 'FAILED');
        console.log('Block:', tx.blockNumber);
        console.log('Logs:', tx.logs.length);
    } else {
        console.log('TX not found');
    }

    // Check the AWPAllocator contract properly - maybe it's a proxy
    const allocatorAddr = '0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA';

    // Read implementation slot (EIP-1967)
    const implSlot = '0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc';
    const impl = await provider.getStorage(allocatorAddr, implSlot);
    console.log('\\nAWPAllocator implementation:', impl);

    // Try getting code at the address
    const code = await provider.getCode(allocatorAddr);
    console.log('Contract has code:', code.length > 2 ? 'yes (' + code.length + ' bytes)' : 'no');

    // Let's also try raw eth_call with different function signatures
    // getAgentStake might have different params
    // Try: getStake(address,uint256)
    const iface = new ethers.Interface([
        'function getAgentStake(address,uint256) view returns (uint256)',
        'function stakes(address,uint256) view returns (uint256)',
        'function agentStakes(address,uint256) view returns (uint256)',
        'function getStake(address,uint256) view returns (uint256)',
    ]);

    const agent = '0x5fD1Aa6e4256A5a2cE11c5EF47B85b01B12c0fdb';
    const worknet = 845300000002n;

    for (const fn of ['getAgentStake', 'stakes', 'agentStakes', 'getStake']) {
        try {
            const data = iface.encodeFunctionData(fn, [agent, worknet]);
            const result = await provider.call({ to: allocatorAddr, data });
            const decoded = ethers.AbiCoder.defaultAbiCoder().decode(['uint256'], result);
            console.log(fn + ': ' + ethers.formatEther(decoded[0]) + ' AWP');
        } catch(e) {
            console.log(fn + ': REVERT');
        }
    }

    // Maybe the allocator stores per-subnet not per-worknet
    // Subnet IDs might be different
    // Let's check all subnets
    const subnetContract = new ethers.Contract(
        '0xab41ee5c44d4568ad802d104a6dab1fe09c590d1',
        [
            'function getAgentStake(address agent) view returns (uint256)',
            'function agentStake(address agent) view returns (uint256)',
            'function stakes(address agent) view returns (uint256)',
            'function totalStake() view returns (uint256)',
            'function minStake() view returns (uint256)',
        ],
        provider
    );

    console.log('\\n=== Subnet Contract (Mine Worknet) ===');
    for (const fn of ['getAgentStake', 'agentStake', 'stakes']) {
        try {
            const result = await subnetContract[fn](agent);
            console.log(fn + ': ' + ethers.formatEther(result) + ' AWP');
        } catch(e) {
            console.log(fn + ': REVERT or not found');
        }
    }
    for (const fn of ['totalStake', 'minStake']) {
        try {
            const result = await subnetContract[fn]();
            console.log(fn + ': ' + ethers.formatEther(result) + ' AWP');
        } catch(e) {
            console.log(fn + ': REVERT or not found');
        }
    }
}

check().catch(console.error);
"""

result = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=45)
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:500])
