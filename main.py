
from blockchain import Blockchain
from mining import mine_block
from verification import verify_blockchain


def show_blocks(blocks):

    for block in blocks:

        print("\n-------------------------")
        print("Block:", block["header"]["number"])
        print("Miner:", block["header"]["miner"])
        print("Records:", block["records"])
        print("Previous Hash:", block["header"]["previous_hash"])
        print("Merkle Root:", block["header"]["merkle_root"])
        print("Nonce:", block["header"]["nonce"])
        print("Hash:", block["hash"])
        print("-------------------------")


def main():

    miner = input("Enter miner name: ")

    if not miner.strip():
        miner = "Miner1"

    chain = Blockchain("chain.json", miner)

    while True:

        print("\n===== BLOCKCHAIN MENU =====")
        print("1. Add transaction")
        print("2. Show waiting transactions")
        print("3. Mining")
        print("4. Verify blockchain")
        print("5. Show all blocks")
        print("0. Exit")

        choice = input("\nChoose option: ")

        if choice == "1":

            record = input("Enter transaction: ")

            try:
                chain.add_record(record)
                print("Transaction added successfully!")

            except ValueError as error:
                print(error)

        elif choice == "2":

            waiting = chain.get_waiting_records()

            print("\nWaiting transactions:")

            if len(waiting) == 0:
                print("No waiting transactions.")

            else:
                for record in waiting:
                    print("-", record)

        elif choice == "3":

            blocks = chain.get_blocks()
            waiting = chain.get_waiting_records()

            new_block = mine_block(
                blocks,
                waiting,
                miner
            )

            chain.save_mined_block(new_block)

            print("\nBlock saved successfully!")

        elif choice == "4":

            blocks = chain.get_blocks()

            valid, message = verify_blockchain(blocks)

            print("\nVerification result:", message)

        elif choice == "5":

            blocks = chain.get_blocks()

            show_blocks(blocks)

        elif choice == "0":

            print("Goodbye!")
            break

        else:

            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
