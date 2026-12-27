import json
import os

from rsa import generate_keys


class Wallet:

    def __init__(self, filename="wallet.json"):
        self.filename = filename

        if not os.path.exists(self.filename):
            self.save_data({})

    def load_data(self):
        with open(self.filename, "r", encoding="utf-8") as file:
            return json.load(file)

    def save_data(self, data):
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def create_account(self, name):
        data = self.load_data()

        if name in data:
            raise ValueError("Account already exists")

        public_key, private_key = generate_keys()

        e, n = public_key

        address = str(e) + ":" + str(n)

        account = {
            "name": name,
            "address": address,
            "public_key": list(public_key),
            "private_key": list(private_key)
        }

        data[name] = account
        self.save_data(data)

        return address

    def get_account(self, name):
        data = self.load_data()

        if name not in data:
            raise ValueError("Account not found")

        return data[name]

    def get_address(self, name):
        return self.get_account(name)["address"]

    def get_public_key(self, name):
        return tuple(self.get_account(name)["public_key"])

    def get_private_key(self, name):
        return tuple(self.get_account(name)["private_key"])

    def get_accounts(self):
        return self.load_data()

    def get_balance(self, name, utxo):
        address = self.get_address(name)

        available = 0
        locked = 0

        for output in utxo.values():
            if output["address"] == address:

                if output.get("locked", False):
                    locked += output["amount"]
                else:
                    available += output["amount"]

        return available, locked


def address_to_public_key(address):
    e, n = address.split(":")
    return int(e), int(n)


if __name__ == "__main__":
    wallet = Wallet()

    for name in ["Alice", "Bob"]:
        if name not in wallet.get_accounts():
            wallet.create_account(name)

    for name, account in wallet.get_accounts().items():
        print("Name:", name)
        print("Address:", account["address"])
        print("Public key:", account["public_key"])
        print()