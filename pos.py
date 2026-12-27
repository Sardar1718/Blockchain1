from my_hash import sha256

from transaction import (
    create_output,
    create_transaction,
    sign_transaction,
    create_reward,
    create_genesis,
    apply_transaction,
    validate_transaction
)


# Get all validators and their stakes
def get_stakes(utxo):
    stakes = {}

    for output in utxo.values():
        if output.get("locked", False):
            address = output["address"]

            stakes[address] = (
                stakes.get(address, 0) + output["amount"]
            )

    return stakes


# Choose validator
def choose_validator(previous_hash, block_number, utxo):
    stakes = get_stakes(utxo)

    total_stake = sum(stakes.values())

    if total_stake == 0:
        raise ValueError("No validators available")

    seed = sha256(
        previous_hash + str(block_number)
    )

    ticket = int(seed, 16) % total_stake

    running_total = 0

    for address in sorted(stakes):
        running_total += stakes[address]

        if running_total > ticket:
            return address

    raise ValueError("Validator not found")


# Create stake transaction
def create_stake(wallet, name, amount, utxo):
    if type(amount) is not int or amount <= 0:
        raise ValueError("Invalid stake amount")

    address = wallet.get_address(name)

    inputs = []
    total = 0

    for key, output in utxo.items():
        if output["address"] != address:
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
        raise ValueError("Insufficient available balance")

    outputs = [
        create_output(address, amount, True)
    ]

    change = total - amount

    if change > 0:
        outputs.append(
            create_output(address, change)
        )

    tx = create_transaction(
        "stake",
        inputs,
        outputs,
        "Stake coins"
    )

    return sign_transaction(
        tx,
        wallet.get_private_key(name)
    )


# Create unstake transaction
def create_unstake(wallet, name, amount, utxo):
    if type(amount) is not int or amount <= 0:
        raise ValueError("Invalid unstake amount")

    address = wallet.get_address(name)

    inputs = []
    total = 0

    for key, output in utxo.items():
        if output["address"] != address:
            continue

        if not output.get("locked", False):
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
        raise ValueError("Insufficient locked balance")

    outputs = [
        create_output(address, amount)
    ]

    remaining = total - amount

    if remaining > 0:
        outputs.append(
            create_output(address, remaining, True)
        )

    tx = create_transaction(
        "unstake",
        inputs,
        outputs,
        "Unstake coins"
    )

    return sign_transaction(
        tx,
        wallet.get_private_key(name)
    )


# Validator reward
def validator_reward(address):
    return create_reward(address)

if __name__ == "__main__":
    from wallet import Wallet
    from transaction import create_faucet, get_balance

    wallet = Wallet()

    for name in ["Victor", "Alice", "Bob"]:
        if name not in wallet.get_accounts():
            wallet.create_account(name)

    utxo = {}

    victor = wallet.get_address("Victor")
    alice = wallet.get_address("Alice")
    bob = wallet.get_address("Bob")

    apply_transaction(create_genesis(victor), utxo)
    apply_transaction(create_faucet(alice), utxo)
    apply_transaction(create_faucet(bob), utxo)

    for name, amount in [("Alice", 30), ("Bob", 20)]:
        tx = create_stake(wallet, name, amount, utxo)

        valid, reason = validate_transaction(tx, utxo)

        print(name, "stake:", valid, reason)

        if valid:
            apply_transaction(tx, utxo)

    print("\nBalances:")

    for name in ["Victor", "Alice", "Bob"]:
        address = wallet.get_address(name)
        print(name, get_balance(address, utxo))

    print("\nValidator experiment:")

    results = {
        victor: 0,
        alice: 0,
        bob: 0
    }

    previous_hash = "0" * 64

    for number in range(1, 101):
        validator = choose_validator(
            previous_hash,
            number,
            utxo
        )

        results[validator] += 1

        previous_hash = sha256(
            previous_hash + str(number) + validator
        )

    print("Victor:", results[victor], "blocks")
    print("Alice:", results[alice], "blocks")
    print("Bob:", results[bob], "blocks")

    tx = create_unstake(wallet, "Alice", 10, utxo)

    valid, reason = validate_transaction(tx, utxo)

    print("\nUnstake:", valid, reason)

    if valid:
        apply_transaction(tx, utxo)

    print("Alice balance:", get_balance(alice, utxo))