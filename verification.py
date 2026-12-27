import json

from blockchain import (
    calculate_block_hash,
    calculate_merkle_root
)

from transaction import (
    validate_transaction,
    apply_transaction
)

from pos import choose_validator
from signature import verify
from wallet import address_to_public_key


def verify_chain(blocks):
    utxo = {}
    funded_accounts = set()
    transaction_ids = set()
    previous_hash = "0" * 64
    genesis_address = None

    if not blocks:
        return False, "Blockchain is empty"

    for index, block in enumerate(blocks):

        def error(reason):
            return False, f"Block {index}: {reason}"

        try:
            # Check block index
            if block["index"] != index:
                return error("Wrong block index")

            # Check previous hash
            if block["previous_hash"] != previous_hash:
                return error("Wrong previous hash")

            transactions = block["transactions"]

            if not transactions:
                return error("Empty block")

            # Check Merkle root
            if block["merkle_root"] != calculate_merkle_root(
                transactions
            ):
                return error("Wrong Merkle root")

            # Check block hash
            if block["hash"] != calculate_block_hash(block):
                return error("Wrong block hash")

            # Check genesis block
            if index == 0:
                if len(transactions) != 1:
                    return error("Invalid genesis block")

                if transactions[0]["type"] != "genesis":
                    return error("Genesis transaction missing")

                if block["validator"] is not None:
                    return error("Genesis cannot have validator")

                if block["signature"] is not None:
                    return error("Genesis cannot have signature")

            else:
                # Check validator using previous UTXO
                expected_validator = choose_validator(
                    previous_hash,
                    index,
                    utxo
                )

                if block["validator"] != expected_validator:
                    return error("Wrong validator")

                # Check validator signature
                public_key = address_to_public_key(
                    block["validator"]
                )

                if type(block["signature"]) is not int:
                    return error("Invalid block signature")

                if not verify(
                    block["hash"],
                    block["signature"],
                    public_key
                ):
                    return error("Invalid block signature")

            reward_count = 0

            # Check all transactions
            for tx in transactions:

                tx_type = tx["type"]

                if tx["id"] in transaction_ids:
                    return error("Duplicate transaction")

                if tx_type == "genesis" and index != 0:
                    return error("Unexpected genesis transaction")

                valid, reason = validate_transaction(
                    tx,
                    utxo,
                    allow_system=True
                )

                if not valid:
                    return error(reason)

                # Check genesis transaction
                if tx_type == "genesis":
                    genesis_address = tx["outputs"][0]["address"]

                # Check faucet
                if tx_type == "faucet":
                    address = tx["outputs"][0]["address"]

                    if address == genesis_address:
                        return error("Genesis validator cannot receive faucet")

                    if address in funded_accounts:
                        return error("Duplicate faucet")

                    funded_accounts.add(address)

                # Check validator reward
                if tx_type == "reward":
                    reward_count += 1

                    if index == 0:
                        return error("Reward in genesis block")

                    if tx["outputs"][0]["address"] != block["validator"]:
                        return error("Reward sent to wrong validator")

                # Update UTXO
                apply_transaction(tx, utxo)

                transaction_ids.add(tx["id"])

            # Exactly one reward per block
            if index > 0 and reward_count != 1:
                return error("Wrong number of rewards")

            # Check total supply
            expected_supply = (
                50
                + 100 * len(funded_accounts)
                + 10 * index
            )

            actual_supply = sum(
                output["amount"]
                for output in utxo.values()
            )

            if actual_supply != expected_supply:
                return error("Invalid total coin supply")

            previous_hash = block["hash"]

        except (KeyError, TypeError, ValueError,
                IndexError, AttributeError) as exc:

            return error("Invalid data: " + str(exc))

    return True, "Blockchain is valid"


def verify_file(filename="chain_pos.json"):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)

        return verify_chain(data["blocks"])

    except (OSError, ValueError, KeyError, TypeError) as exc:
        return False, str(exc)


if __name__ == "__main__":
    valid, reason = verify_file("chain_pos_test.json")

    print("Verification:", valid)
    print("Result:", reason)