import json
import os
import time

from my_hash import sha256
from merkle import merkle_root
from signature import sign
from wallet import Wallet

from transaction import (
    create_genesis,
    create_faucet,
    create_reward,
    create_transfer,
    validate_transaction,
    apply_transaction,
    get_balance
)

from pos import (
    choose_validator,
    create_stake,
    create_unstake
)


def calculate_merkle_root(transactions):
    records = []

    for tx in transactions:
        records.append(
            json.dumps(tx, sort_keys=True)
        )

    return merkle_root(records)


def calculate_block_hash(block):
    header = {
        "index": block["index"],
        "timestamp": block["timestamp"],
        "previous_hash": block["previous_hash"],
        "merkle_root": block["merkle_root"],
        "validator": block["validator"]
    }

    return sha256(
        json.dumps(header, sort_keys=True)
    )


class Blockchain:

    def __init__(self, filename="chain_pos.json",
                 wallet=None):

        self.filename = filename
        self.wallet = wallet if wallet is not None else Wallet()

        if not os.path.exists(self.filename):
            self.create_genesis_block()

    def load_data(self):
        with open(self.filename, "r",
                  encoding="utf-8") as file:
            return json.load(file)

    def save_data(self, data):
        temp = self.filename + ".tmp"

        with open(temp, "w",
                  encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        os.replace(temp, self.filename)

    def create_genesis_block(self):
        accounts = self.wallet.get_accounts()

        if "Victor" not in accounts:
            self.wallet.create_account("Victor")

        address = self.wallet.get_address("Victor")

        tx = create_genesis(address)

        block = {
            "index": 0,
            "timestamp": time.time_ns(),
            "previous_hash": "0" * 64,
            "merkle_root": calculate_merkle_root([tx]),
            "validator": None,
            "transactions": [tx],
            "signature": None
        }

        block["hash"] = calculate_block_hash(block)

        data = {
            "blocks": [block],
            "waiting": [],
            "accounts": {
                "Victor": address
            }
        }

        self.save_data(data)

    def get_blocks(self):
        return self.load_data()["blocks"]

    def get_waiting(self):
        return self.load_data()["waiting"]

    def get_accounts(self):
        return self.load_data()["accounts"]

    def get_utxo(self, data=None):
        if data is None:
            data = self.load_data()

        utxo = {}

        for block in data["blocks"]:
            for tx in block["transactions"]:
                apply_transaction(tx, utxo)

        return utxo

    def get_available_utxo(self, data=None):
        if data is None:
            data = self.load_data()

        utxo = self.get_utxo(data)

        for tx in data["waiting"]:
            for item in tx["inputs"]:
                key = (
                    item["txid"] + ":" +
                    str(item["index"])
                )

                utxo.pop(key, None)

        return utxo

    def get_account_name(self, address):
        for name, account_address in self.get_accounts().items():
            if account_address == address:
                return name

        return address

    def get_account_balance(self, name):
        accounts = self.get_accounts()

        if name not in accounts:
            raise ValueError("Account not found")

        return get_balance(
            accounts[name],
            self.get_utxo()
        )

    def create_account(self, name):
        data = self.load_data()

        if not name.strip():
            raise ValueError("Empty account name")

        if name in data["accounts"]:
            raise ValueError("Account already exists")

        if name not in self.wallet.get_accounts():
            self.wallet.create_account(name)

        address = self.wallet.get_address(name)

        if address in data["accounts"].values():
            raise ValueError("Address already registered")

        tx = create_faucet(address)

        data["accounts"][name] = address
        data["waiting"].append(tx)

        self.save_data(data)

        print("Account created:", name)
        print("100 coins waiting for confirmation")

        return address

    def add_transaction(self, tx):
        data = self.load_data()

        if tx["type"] not in [
            "transfer", "stake", "unstake"
        ]:
            raise ValueError("System transaction not allowed")

        utxo = self.get_available_utxo(data)

        valid, reason = validate_transaction(tx, utxo)

        if not valid:
            raise ValueError(reason)

        data["waiting"].append(tx)

        self.save_data(data)

        print("Transaction added")
        print("ID:", tx["id"])

        return tx["id"]

    def transfer(self, sender, receiver, amount):
        accounts = self.get_accounts()

        if sender not in accounts:
            raise ValueError("Sender not found")

        if receiver not in accounts:
            raise ValueError("Receiver not found")

        if self.wallet.get_address(sender) != accounts[sender]:
            raise ValueError("Wrong sender wallet")

        class TransferWallet:
            def get_address(inner_self, name):
                return accounts[name]

            def get_private_key(inner_self, name):
                return self.wallet.get_private_key(name)

        tx = create_transfer(
            TransferWallet(),
            sender,
            receiver,
            amount,
            self.get_available_utxo()
        )

        return self.add_transaction(tx)

    def stake(self, name, amount):
        accounts = self.get_accounts()

        if name not in accounts:
            raise ValueError("Account not found")

        if self.wallet.get_address(name) != accounts[name]:
            raise ValueError("Wrong wallet")

        tx = create_stake(
            self.wallet,
            name,
            amount,
            self.get_available_utxo()
        )

        return self.add_transaction(tx)

    def unstake(self, name, amount):
        accounts = self.get_accounts()

        if name not in accounts:
            raise ValueError("Account not found")

        if self.wallet.get_address(name) != accounts[name]:
            raise ValueError("Wrong wallet")

        tx = create_unstake(
            self.wallet,
            name,
            amount,
            self.get_available_utxo()
        )

        return self.add_transaction(tx)

    def next_validator(self):
        data = self.load_data()

        previous_block = data["blocks"][-1]

        return choose_validator(
            previous_block["hash"],
            previous_block["index"] + 1,
            self.get_utxo(data)
        )

    def create_block(self):
        data = self.load_data()

        previous_block = data["blocks"][-1]
        block_number = previous_block["index"] + 1

        utxo = self.get_utxo(data)

        validator = choose_validator(
            previous_block["hash"],
            block_number,
            utxo
        )

        validator_name = None

        for name, account in self.wallet.get_accounts().items():
            if account["address"] == validator:
                validator_name = name
                break

        if validator_name is None:
            name = self.get_account_name(validator)
            raise ValueError(
                "Validator's turn: " + name
            )

        transactions = []

        funded = set()

        for old_block in data["blocks"]:
            for old_tx in old_block["transactions"]:
                if old_tx["type"] in ["genesis", "faucet"]:
                    funded.add(
                        old_tx["outputs"][0]["address"]
                    )

        for tx in data["waiting"]:
            if tx["type"] not in [
                "faucet", "transfer", "stake", "unstake"
            ]:
                raise ValueError("Invalid waiting transaction type")

            valid, reason = validate_transaction(
                tx,
                utxo,
                allow_system=(tx["type"] == "faucet")
            )

            if not valid:
                raise ValueError(reason)

            if tx["type"] == "faucet":
                address = tx["outputs"][0]["address"]

                if address in funded:
                    raise ValueError("Duplicate faucet")

                if address not in data["accounts"].values():
                    raise ValueError("Unknown account")

                funded.add(address)

            apply_transaction(tx, utxo)
            transactions.append(tx)

        reward = create_reward(validator)

        transactions.append(reward)

        block = {
            "index": block_number,
            "timestamp": time.time_ns(),
            "previous_hash": previous_block["hash"],
            "merkle_root": calculate_merkle_root(
                transactions
            ),
            "validator": validator,
            "transactions": transactions
        }

        block["hash"] = calculate_block_hash(block)

        private_key = self.wallet.get_private_key(
            validator_name
        )

        block["signature"] = sign(
            block["hash"],
            private_key
        )

        data["blocks"].append(block)
        data["waiting"] = []

        self.save_data(data)

        print("Block created:", block_number)
        print("Validator:", validator_name)
        print("Reward: 10 coins")

        return block

    def show_balances(self):
        data = self.load_data()
        utxo = self.get_utxo(data)

        print("\nAccount balances:")

        for name, address in data["accounts"].items():
            available, locked = get_balance(
                address, utxo
            )

            print(
                name,
                "| Available:", available,
                "| Locked:", locked
            )

    def show_blocks(self):
        for block in self.get_blocks():
            print("\nBlock:", block["index"])
            print("Hash:", block["hash"])
            print("Previous hash:", block["previous_hash"])
            print("Merkle root:", block["merkle_root"])

            if block["validator"] is None:
                print("Validator: Genesis")
            else:
                print(
                    "Validator:",
                    self.get_account_name(block["validator"])
                )

            print("Transactions:", len(block["transactions"]))