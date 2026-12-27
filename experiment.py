import tempfile
import os
from collections import Counter

from blockchain import Blockchain
from wallet import Wallet
from verification import verify_chain
from pos import get_stakes


def experiment():
    with tempfile.TemporaryDirectory() as folder:

        wallet = Wallet(
            os.path.join(folder, "wallet.json")
        )

        chain = Blockchain(
            os.path.join(folder, "chain_pos.json"),
            wallet
        )

        # Create accounts
        chain.create_account("Alice")
        chain.create_account("Bob")

        chain.create_block()

        # Set validator stakes
        chain.stake("Alice", 30)
        chain.stake("Bob", 20)

        chain.create_block()

        stakes = get_stakes(chain.get_utxo())
        total_stake = sum(stakes.values())

        results = Counter()

        print("\n--- INITIAL STAKES ---")

        for name, address in chain.get_accounts().items():
            print(name, ":", stakes.get(address, 0))

        print("\n--- CREATING 100 BLOCKS ---")

        for i in range(100):

            block = chain.create_block()

            validator = chain.get_account_name(
                block["validator"]
            )

            results[validator] += 1

        print("\n========== RESULTS ==========")

        for name, address in chain.get_accounts().items():

            expected = (
                stakes.get(address, 0) / total_stake * 100
            )

            actual = results[name]

            print(
                name,
                "| Stake:", stakes.get(address, 0),
                "| Expected:", str(expected) + "%",
                "| Actual:", str(actual) + "%",
                "| Blocks:", actual
            )

        print("\nTotal experimental blocks:", sum(results.values()))

        print("Total blockchain blocks:", len(chain.get_blocks()))

        chain.show_balances()

        valid, reason = verify_chain(chain.get_blocks())

        print("\nVerification:", valid)
        print("Result:", reason)


if __name__ == "__main__":
    experiment()