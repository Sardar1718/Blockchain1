
from my_hash import sha256


def merkle_root(records):
    if not records:
        return sha256("")

    hashes = []

    for record in records:
        hashes.append(sha256(str(record)))

    while len(hashes) > 1:

        if len(hashes) % 2 == 1:
            hashes.append(hashes[-1])

        new_hashes = []

        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            new_hashes.append(sha256(combined))

        hashes = new_hashes

    return hashes[0]


def merkle_proof(records, record_index):
    if record_index < 0 or record_index >= len(records):
        raise IndexError("Invalid record index")

    hashes = []

    for record in records:
        hashes.append(sha256(str(record)))

    index = record_index
    proof = []

    while len(hashes) > 1:

        if len(hashes) % 2 == 1:
            hashes.append(hashes[-1])

        if index % 2 == 0:
            sibling_index = index + 1
            side = "right"
        else:
            sibling_index = index - 1
            side = "left"

        proof.append({
            "hash": hashes[sibling_index],
            "side": side
        })

        new_hashes = []

        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            new_hashes.append(sha256(combined))

        hashes = new_hashes
        index = index // 2

    return proof


def verify_merkle_proof(record, proof, expected_root):
    current_hash = sha256(str(record))

    for item in proof:

        if item["side"] == "left":
            current_hash = sha256(
                item["hash"] + current_hash
            )
        else:
            current_hash = sha256(
                current_hash + item["hash"]
            )

    return current_hash == expected_root
