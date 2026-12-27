import json
import time

from my_hash import sha256
from signature import sign, verify
from wallet import address_to_public_key


FAUCET_AMOUNT = 100
REWARD_AMOUNT = 10
GENESIS_AMOUNT = 50


def transaction_message(tx):
    inputs = []

    for item in tx["inputs"]:
        inputs.append({
            "txid": item["txid"],
            "index": item["index"]
        })

    data = {
        "type": tx["type"],
        "inputs": inputs,
        "outputs": tx["outputs"],
        "note": tx["note"],
        "timestamp": tx["timestamp"]
    }

    return json.dumps(data, sort_keys=True)


def calculate_txid(tx):
    return sha256(transaction_message(tx))


def create_output(address, amount, locked=False):
    return {
        "address": address,
        "amount": amount,
        "locked": locked
    }


def create_transaction(tx_type, inputs, outputs, note=""):
    tx = {
        "type": tx_type,
        "inputs": inputs,
        "outputs": outputs,
        "note": note,
        "timestamp": time.time_ns()
    }

    tx["id"] = calculate_txid(tx)

    return tx


def create_faucet(address):
    return create_transaction(
        "faucet",
        [],
        [create_output(address, FAUCET_AMOUNT)],
        "New account"
    )


def create_reward(address):
    return create_transaction(
        "reward",
        [],
        [create_output(address, REWARD_AMOUNT)],
        "Validator reward"
    )


def create_genesis(address):
    return create_transaction(
        "genesis",
        [],
        [create_output(address, GENESIS_AMOUNT, True)],
        "Genesis validator"
    )


def get_balance(address, utxo):
    available = 0
    locked = 0

    for output in utxo.values():
        if output["address"] == address:
            if output.get("locked", False):
                locked += output["amount"]
            else:
                available += output["amount"]

    return available, locked


def sign_transaction(tx, private_key):
    message = transaction_message(tx)

    for item in tx["inputs"]:
        item["signature"] = sign(message, private_key)

    return tx


def create_transfer(wallet, sender, receiver, amount, utxo):
    if type(amount) is not int or amount <= 0:
        raise ValueError("Invalid amount")

    sender_address = wallet.get_address(sender)
    receiver_address = wallet.get_address(receiver)

    inputs = []
    total = 0

    for key, output in utxo.items():
        if output["address"] != sender_address:
            continue

        if output.get("locked", False):
            continue

        txid, index = key.rsplit(":", 1)

        inputs.append({
            "txid": txid,
            "index": int(index)
        })

        total += output["amount"]

        if total >= amount:
            break

    if total < amount:
        raise ValueError("Insufficient balance")

    outputs = [
        create_output(receiver_address, amount)
    ]

    change = total - amount

    if change > 0:
        outputs.append(
            create_output(sender_address, change)
        )

    tx = create_transaction(
        "transfer",
        inputs,
        outputs,
        sender + " -> " + receiver
    )

    private_key = wallet.get_private_key(sender)

    return sign_transaction(tx, private_key)


def validate_transaction(tx, utxo, allow_system=False):
    try:
        return _validate_transaction(
            tx, utxo, allow_system
        )

    except (KeyError, TypeError, ValueError, AttributeError):
        return False, "Invalid transaction format"


def _validate_transaction(tx, utxo, allow_system):
    if tx["id"] != calculate_txid(tx):
        return False, "Invalid transaction ID"

    tx_type = tx["type"]
    inputs = tx["inputs"]
    outputs = tx["outputs"]

    if not outputs:
        return False, "No outputs"

    for output in outputs:
        amount = output["amount"]

        if type(amount) is not int or amount <= 0:
            return False, "Invalid output amount"

        if type(output.get("locked")) is not bool:
            return False, "Invalid locked status"

        e, n = address_to_public_key(output["address"])

        if not 1 < e < n or n.bit_length() < 512:
            return False, "Invalid address"

    system_amounts = {
        "faucet": FAUCET_AMOUNT,
        "reward": REWARD_AMOUNT,
        "genesis": GENESIS_AMOUNT
    }

    if tx_type in system_amounts:
        if not allow_system:
            return False, "System transaction not allowed"

        if inputs or len(outputs) != 1:
            return False, "Invalid system transaction"

        if outputs[0]["amount"] != system_amounts[tx_type]:
            return False, "Invalid system amount"

        if outputs[0]["locked"] != (tx_type == "genesis"):
            return False, "Invalid system output"

        return True, "Valid system transaction"

    if tx_type not in ["transfer", "stake", "unstake"]:
        return False, "Unknown transaction type"

    if not inputs:
        return False, "No inputs"

    used_inputs = set()
    total_input = 0
    owner = None

    message = transaction_message(tx)

    for item in inputs:
        if type(item["index"]) is not int or item["index"] < 0:
            return False, "Invalid input index"

        key = item["txid"] + ":" + str(item["index"])

        if key in used_inputs:
            return False, "Double spending"

        used_inputs.add(key)

        if key not in utxo:
            return False, "Input does not exist or already spent"

        previous_output = utxo[key]
        address = previous_output["address"]

        if owner is None:
            owner = address

        if address != owner:
            return False, "Different input owners"

        locked = previous_output.get("locked", False)

        if locked and tx_type != "unstake":
            return False, "Cannot spend locked coins"

        if tx_type == "unstake" and not locked:
            return False, "Input is not locked"

        public_key = address_to_public_key(address)

        if type(item["signature"]) is not int:
            return False, "Invalid signature"

        if not verify(message, item["signature"], public_key):
            return False, "Wrong signature"

        total_input += previous_output["amount"]

    total_output = sum(
        output["amount"] for output in outputs
    )

    if total_input != total_output:
        return False, "Input and output amounts differ"

    if tx_type == "transfer":
        for output in outputs:
            if output["locked"]:
                return False, "Transfer cannot lock coins"

    if tx_type in ["stake", "unstake"]:
        for output in outputs:
            if output["address"] != owner:
                return False, "Wrong stake owner"

    if tx_type == "stake":
        if not any(output["locked"] for output in outputs):
            return False, "No locked stake"

    if tx_type == "unstake":
        if not any(not output["locked"] for output in outputs):
            return False, "No unlocked coins"

        remaining_stake = sum(
            output["amount"]
            for key, output in utxo.items()
            if output.get("locked", False)
            and key not in used_inputs
        )

        remaining_stake += sum(
            output["amount"]
            for output in outputs
            if output["locked"]
        )

        if remaining_stake == 0:
            return False, "Cannot remove the last stake"

    return True, "Valid transaction"


def apply_transaction(tx, utxo):
    for item in tx["inputs"]:
        key = item["txid"] + ":" + str(item["index"])
        del utxo[key]

    for index, output in enumerate(tx["outputs"]):
        key = tx["id"] + ":" + str(index)
        utxo[key] = output.copy()

    return utxo

if __name__ == "__main__":
    from wallet import Wallet

    wallet = Wallet()

    for name in ["Alice", "Bob"]:
        if name not in wallet.get_accounts():
            wallet.create_account(name)

    utxo = {}

    alice = wallet.get_address("Alice")
    bob = wallet.get_address("Bob")

    faucet_alice = create_faucet(alice)
    faucet_bob = create_faucet(bob)

    for tx in [faucet_alice, faucet_bob]:
        valid, reason = validate_transaction(
            tx, utxo, allow_system=True
        )

        if not valid:
            raise ValueError(reason)

        apply_transaction(tx, utxo)

    print("Before transfer:")
    print("Alice:", get_balance(alice, utxo))
    print("Bob:", get_balance(bob, utxo))

    tx = create_transfer(
        wallet, "Alice", "Bob", 30, utxo
    )

    valid, reason = validate_transaction(tx, utxo)

    print("\nTransaction valid:", valid)
    print("Reason:", reason)

    if valid:
        apply_transaction(tx, utxo)

    print("\nAfter transfer:")
    print("Alice:", get_balance(alice, utxo))
    print("Bob:", get_balance(bob, utxo))

    valid, reason = validate_transaction(tx, utxo)

    print("\nDouble spending:", valid)
    print("Reason:", reason)

    try:
        create_transfer(
            wallet, "Alice", "Bob", 500, utxo
        )
    except ValueError as error:
        print("\nInvalid transfer:", error)