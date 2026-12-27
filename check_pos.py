from blockchain import Blockchain

chain = Blockchain("chain_pos_test.json")

if len(chain.get_blocks()) == 1 and not chain.get_accounts().keys() - {"Victor"}:

    print("\n--- GENESIS ---")
    chain.show_balances()

    print("\n--- CREATE ACCOUNTS ---")
    chain.create_account("Alice")
    chain.create_account("Bob")

    print("\n--- BLOCK 1 ---")
    chain.create_block()
    chain.show_balances()

    print("\n--- TRANSFER ---")
    chain.transfer("Alice", "Bob", 30)

    print("\n--- BLOCK 2 ---")
    chain.create_block()
    chain.show_balances()

    print("\n--- INVALID TRANSFER ---")

    try:
        chain.transfer("Alice", "Bob", 500)
    except ValueError as error:
        print("Rejected:", error)

    print("\n--- STAKE ---")
    chain.stake("Bob", 50)

    print("\n--- BLOCK 3 ---")
    chain.create_block()
    chain.show_balances()

    print("\n--- LOCKED COINS TEST ---")

    try:
        chain.transfer("Bob", "Alice", 130)
    except ValueError as error:
        print("Rejected:", error)

    print("\n--- NEW BLOCKS ---")

    for i in range(5):
        chain.create_block()

else:
    print("Test chain already exists")

chain.show_balances()
chain.show_blocks()