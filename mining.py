
import time

from blockchain import calculate_block_hash
from merkle import merkle_root


DIFFICULTY = 2
MINING_REWARD = 50


def mine_block(blocks, waiting_records, miner):

    records = waiting_records.copy()

    records.insert(
        0,
        f"Reward -> {miner}: {MINING_REWARD}"
    )

    previous_block = blocks[-1]

    header = {
        "number": len(blocks),
        "timestamp": int(time.time()),
        "previous_hash": previous_block["hash"],
        "merkle_root": merkle_root(records),
        "miner": miner,
        "nonce": 0
    }

    print("\nMining started...")

    while True:

        block_hash = calculate_block_hash(header)

        if block_hash.startswith("0" * DIFFICULTY):
            break

        header["nonce"] += 1

    new_block = {
        "header": header,
        "records": records,
        "hash": block_hash
    }

    print("Block successfully mined!")
    print("Nonce:", header["nonce"])
    print("Hash:", block_hash)

    return new_block
