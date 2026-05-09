import subprocess

code = """
const { ethers } = require('ethers');
const provider = new ethers.JsonRpcProvider('https://mainnet.base.org');

async function check() {
    // Get full TX details for the reallocate
    const tx = await provider.getTransaction('0xe960287c434ccbe2fecdc80aa6c64f7df7876ee33c48c24af97d2b66932f7f31');
    console.log('=== Reallocate TX ===');
    console.log('From:', tx.from);
    console.log('To:', tx.to);
    console.log('Data:', tx.data.substring(0, 200));

    const receipt = await provider.getTransactionReceipt('0xe960287c434ccbe2fecdc80aa6c64f7df7876ee33c48c24af97d2b66932f7f31');
    console.log('\\nLogs:');
    for (const log of receipt.logs) {
        console.log('  Address:', log.address);
        console.log('  Topics:', log.topics);
        console.log('  Data:', log.data.substring(0, 200));
        console.log('  ---');
    }

    // Check the AWPAllocator implementation contract
    const implAddr = '0x1824053fda0e8ff9183cca739411d5dc48359ec7';
    const implCode = await provider.getCode(implAddr);
    console.log('\\nImplementation code length:', implCode.length);

    // Get the allocator ABI by trying to read storage
    // Slot 0 might have version/owner
    for (let i = 0; i < 5; i++) {
        const val = await provider.getStorage('0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA', i);
        if (val !== '0x0000000000000000000000000000000000000000000000000000000000000000') {
            console.log('Storage slot ' + i + ':', val);
        }
    }

    // Try to find the staking via recent allocation events
    // Look for events on the allocator from our reallocate tx
    const allocator = '0x0000D6BB5e040E35081b3AaF59DD71b21C9800AA';

    // Decode the log from reallocate
    // Common event signatures
    const events = [
        'event Allocated(address indexed agent, uint256 indexed worknetId, address indexed staker, uint256 amount)',
        'event Reallocated(address indexed agent, uint256 indexed fromWorknet, uint256 indexed toWorknet, uint256 amount)',
        'event StakeChanged(address indexed agent, uint256 indexed worknetId, uint256 newStake)',
    ];

    const iface = new ethers.Interface(events);
    for (const log of receipt.logs) {
        for (const ev of events) {
            try {
                const parsed = iface.parseLog({ topics: log.topics, data: log.data });
                if (parsed) {
                    console.log('\\nDecoded event:', parsed.name);
                    console.log('Args:', parsed.args.toString());
                }
            } catch(e) {}
        }
    }

    // Also check the awp CLI staking commands
    // Let me look at recent allocate/reallocate events on the allocator
    const latestBlock = await provider.getBlockNumber();
    console.log('\\nLatest block:', latestBlock);
    console.log('Reallocate TX block:', receipt.blockNumber);
    console.log('Blocks ago:', latestBlock - receipt.blockNumber);

    // Try to get events from the subnet contract (Mine Worknet token)
    const mineToken = '0xa1008600d8a5dc0334105eeeca3f1f478a63cafe';
    const tokenCode = await provider.getCode(mineToken);
    console.log('\\nMine token code length:', tokenCode.length);
}

check().catch(console.error);
"""

result = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=45)
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:500])
