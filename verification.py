
from blockchain import calculate_block_hash
from merkle import merkle_root

from mining import DIFFICULTY


def verify_blockchain(blocks):

    if len(blocks) == 0:
        return False, "Blockchain is empty"

    for i in range(len(blocks)):

        block = blocks[i]
        header = block["header"]

        # Check block number
        if header["number"] != i:
            return False, f"Block {i}: incorrect number"

        # Check Genesis Block
        if i == 0:

            if header["previous_hash"] != "0" * 64:
                return False, "Genesis block is invalid"

        else:

            previous_block = blocks[i - 1]

            if header["previous_hash"] != previous_block["hash"]:
                return False, f"Block {i}: previous hash is incorrect"

        # Check Merkle Root
        calculated_root = merkle_root(block["records"])

        if calculated_root != header["merkle_root"]:
            return False, f"Block {i}: Merkle Root is incorrect"

        # Check Block Hash
        calculated_hash = calculate_block_hash(header)

        if calculated_hash != block["hash"]:
            return False, f"Block {i}: Hash is incorrect"

        # Check Proof of Work
        if i > 0:

            if not block["hash"].startswith("0" * DIFFICULTY):
                return False, f"Block {i}: Proof of Work is invalid"

    return True, "Blockchain is valid"
