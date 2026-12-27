import sys
from datetime import datetime

from blockchain import Blockchain
from wallet import Wallet
from verification import verify_chain


wallet_file = "wallet.json"

if len(sys.argv) > 1:
    wallet_file = sys.argv[1]

wallet = Wallet(wallet_file)
chain = Blockchain("chain_pos.json", wallet)


def show_menu():
    print("\n========== BLOCKCHAIN PoS ==========")
    print("1. Create account")
    print("2. Show accounts and balances")
    print("3. Send coins")
    print("4. Stake coins")
    print("5. Unstake coins")
    print("6. Create block")
    print("7. Blockchain Explorer")
    print("8. Search transaction")
    print("9. Account transaction history")
    print("10. Show waiting transactions")
    print("11. Verify blockchain")
    print("12. Show next validator")
    print("0. Exit")
    print("====================================")


def show_transaction(tx):
    print("\nTransaction ID:", tx["id"])
    print("Type:", tx["type"])
    print("Note:", tx["note"])

    timestamp = datetime.fromtimestamp(
        tx["timestamp"] / 1_000_000_000
    )

    print("Time:", timestamp)

    print("Inputs:")

    if not tx["inputs"]:
        print("  No inputs")

    for item in tx["inputs"]:
        print("  Transaction:", item["txid"])
        print("  Output index:", item["index"])

    print("Outputs:")

    for output in tx["outputs"]:
        name = chain.get_account_name(
            output["address"]
        )

        print(
            " ", name,
            "| Amount:", output["amount"],
            "| Locked:", output["locked"]
        )


def blockchain_explorer():
    blocks = chain.get_blocks()

    for block in blocks:
        print("\n" + "=" * 60)
        print("Block:", block["index"])

        timestamp = datetime.fromtimestamp(
            block["timestamp"] / 1_000_000_000
        )

        print("Time:", timestamp)
        print("Hash:", block["hash"])
        print("Previous hash:", block["previous_hash"])
        print("Merkle root:", block["merkle_root"])

        if block["validator"] is None:
            print("Validator: Genesis")
        else:
            print(
                "Validator:",
                chain.get_account_name(
                    block["validator"]
                )
            )

        print("Transactions:", len(block["transactions"]))

        for tx in block["transactions"]:
            show_transaction(tx)


def search_transaction():
    txid = input("Enter transaction ID: ").strip()

    for block in chain.get_blocks():
        for tx in block["transactions"]:
            if tx["id"] == txid:
                print("\nStatus: Confirmed")
                print("Block:", block["index"])
                show_transaction(tx)
                return

    for tx in chain.get_waiting():
        if tx["id"] == txid:
            print("\nStatus: Waiting")
            show_transaction(tx)
            return

    print("Transaction not found")


def account_history():
    name = input("Account name: ").strip()

    accounts = chain.get_accounts()

    if name not in accounts:
        print("Account not found")
        return

    address = accounts[name]

    previous_outputs = {}
    found = False

    print("\nTransaction history:", name)

    for block in chain.get_blocks():
        for tx in block["transactions"]:

            involved = False

            for item in tx["inputs"]:
                key = (
                    item["txid"] + ":" +
                    str(item["index"])
                )

                output = previous_outputs.get(key)

                if output is not None:
                    if output["address"] == address:
                        involved = True

            for index, output in enumerate(tx["outputs"]):

                if output["address"] == address:
                    involved = True

                key = tx["id"] + ":" + str(index)

                previous_outputs[key] = output

            if involved:
                print("\nStatus: Confirmed")
                print("Block:", block["index"])
                show_transaction(tx)
                found = True

    for tx in chain.get_waiting():
        involved = False

        for item in tx["inputs"]:
            key = item["txid"] + ":" + str(item["index"])
            output = previous_outputs.get(key)

            if output is not None:
                if output["address"] == address:
                    involved = True

        for output in tx["outputs"]:
            if output["address"] == address:
                involved = True

        if involved:
            print("\nStatus: Waiting")
            show_transaction(tx)
            found = True

    if not found:
        print("No transactions found")


def show_waiting():
    transactions = chain.get_waiting()

    print("\nWaiting transactions:", len(transactions))

    for tx in transactions:
        show_transaction(tx)


def main():
    print("Blockchain Technologies 1")
    print("Assignment 2")
    print("Wallet:", wallet_file)

    while True:
        show_menu()

        choice = input("Choose option: ").strip()

        try:

            if choice == "1":
                name = input("Account name: ").strip()
                chain.create_account(name)

            elif choice == "2":
                chain.show_balances()

            elif choice == "3":
                sender = input("Sender: ").strip()
                receiver = input("Receiver: ").strip()
                amount = int(input("Amount: "))

                chain.transfer(sender, receiver, amount)

            elif choice == "4":
                name = input("Account name: ").strip()
                amount = int(input("Stake amount: "))

                chain.stake(name, amount)

            elif choice == "5":
                name = input("Account name: ").strip()
                amount = int(input("Unstake amount: "))

                chain.unstake(name, amount)

            elif choice == "6":
                chain.create_block()

            elif choice == "7":
                blockchain_explorer()

            elif choice == "8":
                search_transaction()

            elif choice == "9":
                account_history()

            elif choice == "10":
                show_waiting()

            elif choice == "11":
                valid, reason = verify_chain(
                    chain.get_blocks()
                )

                print("Verification:", valid)
                print("Result:", reason)

            elif choice == "12":
                address = chain.next_validator()

                print(
                    "Next validator:",
                    chain.get_account_name(address)
                )

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Invalid option")

        except (ValueError, KeyError, OSError) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()