import copy
import json

from blockchain import (
    calculate_block_hash,
    calculate_merkle_root
)

from transaction import calculate_txid
from verification import verify_chain
from signature import sign
from wallet import Wallet


wallet = Wallet()


def load_blocks():
    with open(
        "chain_pos_test.json",
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)["blocks"]


def show_result(name, blocks):
    valid, reason = verify_chain(blocks)

    print("\n" + name)
    print("Verification:", valid)
    print("Reason:", reason)


def find_transfer(blocks):
    for block in blocks:
        for tx in block["transactions"]:
            if tx["type"] == "transfer":
                return block, tx

    raise ValueError("Transfer not found")


def rebuild_block(block):
    block["merkle_root"] = calculate_merkle_root(
        block["transactions"]
    )

    block["hash"] = calculate_block_hash(block)

    for name, account in wallet.get_accounts().items():
        if account["address"] == block["validator"]:
            block["signature"] = sign(
                block["hash"],
                wallet.get_private_key(name)
            )
            return

    raise ValueError("Validator key not found")


# Original blockchain
original = load_blocks()

show_result("ORIGINAL BLOCKCHAIN", original)


# Attack 1: Change transaction amount
blocks = copy.deepcopy(original)

block, tx = find_transfer(blocks)

tx["outputs"][0]["amount"] = 999

show_result("ATTACK 1: Changed amount", blocks)


# Attack 2: Double spending
blocks = copy.deepcopy(original)

block, tx = find_transfer(blocks)

duplicate = copy.deepcopy(tx)

duplicate["note"] = "Double spending attack"
duplicate["timestamp"] += 1
duplicate["id"] = calculate_txid(duplicate)

block["transactions"].append(duplicate)

rebuild_block(block)

show_result("ATTACK 2: Double spending", blocks)


# Attack 3: Fake transaction signature
blocks = copy.deepcopy(original)

block, tx = find_transfer(blocks)

tx["inputs"][0]["signature"] = 1

rebuild_block(block)

show_result("ATTACK 3: Fake signature", blocks)


# Attack 4: Wrong validator
blocks = copy.deepcopy(original)

block = blocks[1]

block["validator"] = wallet.get_address("Bob")

rebuild_block(block)

show_result("ATTACK 4: Wrong validator", blocks)