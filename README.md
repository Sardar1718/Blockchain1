# Blockchain Technologies 1 — Assignment 2

## Student Information

- **Student:** Amangeldin Sardar
- **Group:** SE-2511
- **Language:** Python
- **Branch:** assignment-2

## Project Description

This project extends the blockchain developed in Assignment 1 by introducing RSA encryption, digital signatures, accounts, wallets, UTXO transactions, and Proof of Stake consensus.

The project uses custom implementations of cryptographic algorithms without external cryptographic or blockchain libraries.

## Main Features

- Custom SHA-256 hashing
- Merkle Tree
- RSA encryption and decryption
- RSA digital signatures
- Account and wallet management
- UTXO transaction model
- Faucet transactions
- Coin transfers
- Staking and unstaking
- Proof of Stake consensus
- Validator rewards
- Blockchain verification
- Blockchain Explorer
- Multiple console clients
- Automated unit tests

## Project Structure

| File | Description |
|---|---|
| `my_hash.py` | Custom SHA-256 implementation |
| `merkle.py` | Merkle Tree implementation |
| `rsa.py` | RSA key generation, encryption and decryption |
| `signature.py` | Digital signature creation and verification |
| `wallet.py` | Account and wallet management |
| `transaction.py` | Transactions and UTXO validation |
| `pos.py` | Proof of Stake and validator selection |
| `blockchain.py` | Blockchain management and block creation |
| `verification.py` | Blockchain verification |
| `main.py` | Console client and Blockchain Explorer |
| `attacks.py` | Demonstration of four blockchain attacks |
| `experiment.py` | Proof of Stake experiment with 100 blocks |
| `check_pos.py` | Blockchain demonstration scenario |
| `mining.py` | Proof of Work module retained from Assignment 1 |
| `chain.json` | Assignment 1 blockchain |
| `chain_pos.json` | Assignment 2 blockchain |
| `chain_pos_test.json` | Demonstration blockchain |
| `wallet.json` | Local private wallet, excluded from Git |
| `tests/` | Automated unit tests |

## Task 1 — Asymmetric Encryption

RSA is implemented manually using:

- Miller-Rabin primality testing
- Euclidean algorithm
- Extended Euclidean algorithm
- Modular exponentiation
- Modular inverse

RSA keys have a modulus of at least 512 bits. Each key generation creates a new key pair.

## Task 2 — Digital Signatures

Messages are hashed using the custom SHA-256 algorithm. The resulting hash is signed using the RSA private key and verified using the corresponding public key.

Modified messages and incorrect public keys are rejected.

## Task 3 — Accounts and Wallets

Each account has a readable name, public key, private key, and address.

The public key is used as the account address. Private keys are stored separately in a local wallet file.

New accounts receive 100 coins through faucet transactions. Account balances are calculated from UTXO.

## Task 4 — Transactions and UTXO

Supported transaction types:

- Genesis
- Faucet
- Transfer
- Stake
- Unstake
- Reward

Transactions contain inputs, outputs, transaction ID, timestamp, note, and signatures for spending inputs.

Transaction validation prevents double spending, invalid signatures, insufficient balances, invalid amounts, and unauthorized spending of locked coins.

## Task 5 — Proof of Stake

Proof of Stake replaces Proof of Work in Assignment 2.

The genesis block creates 50 locked coins for the initial validator, Victor.

Validator selection is deterministic and proportional to the amount of locked coins.

The selection algorithm uses:

1. The previous block hash and current block number.
2. SHA-256 to generate a selection seed.
3. Modular arithmetic to calculate a ticket.
4. Cumulative stakes sorted by validator address.

The selected validator signs the block using their private key and receives a reward of 10 coins.

## Task 6 — Blockchain Verification

The verification module checks:

- Block indices
- Previous block hashes
- Block hashes
- Merkle roots
- Transaction signatures
- UTXO consistency
- Double spending
- Locked coin restrictions
- Validator selection
- Validator signatures
- Faucet and reward rules
- Total coin supply

### Attack Demonstration Results

| Attack | Result |
|---|---|
| Changed transaction amount | Detected |
| Double spending | Detected |
| Fake transaction signature | Detected |
| Wrong validator | Detected |

All four attacks were successfully detected.

## Task 7 — Console Client and Explorer

The console client provides the following options:

1. Create account
2. Show accounts and balances
3. Send coins
4. Stake coins
5. Unstake coins
6. Create block
7. Blockchain Explorer
8. Search transaction
9. Account transaction history
10. Show waiting transactions
11. Verify blockchain
12. Show next validator
0. Exit

## How to Run

Python 3 is required. No external packages are needed.

Start the console client:

```bash
python main.py
```

Run the blockchain demonstration:

```bash
python check_pos.py
```

Verify the demonstration blockchain:

```bash
python verification.py
```

Run the attack demonstration after creating the demonstration blockchain:

```bash
python attacks.py
```

Run the Proof of Stake experiment:

```bash
python experiment.py
```

Run Assignment 2 unit tests:

```bash
python -m unittest discover -s tests -p "test_assignment2.py" -v
```

## Multiple Clients

Open two separate terminals and execute the following command in each terminal:

```bash
python main.py
```

Both clients access the same blockchain file, `chain_pos.json`.

Changes saved by one client become visible to the other client when it reads the blockchain again.

Write operations should be performed sequentially.

## Proof of Stake Experiment

An experiment was performed using 100 signed blocks and three validators.

| Validator | Stake | Expected | Actual |
|---|---:|---:|---:|
| Victor | 50 | 50% | 46% |
| Alice | 30 | 30% | 28% |
| Bob | 20 | 20% | 26% |
| Total | 100 | 100% | 100% |

The results are consistent with stake-weighted validator selection.

The experimental blockchain contained 103 blocks, including the genesis block and two preparation blocks.

Blockchain verification was successful.

## Unit Test Results

All 27 Assignment 2 unit tests passed successfully.

- Tests passed: 27
- Failures: 0
- Errors: 0
- Execution time: 5.675 seconds

## Known Limitations

- This project is intended for educational purposes only.
- RSA uses a simplified implementation without secure padding.
- A 512-bit RSA modulus is not secure for real-world applications.
- Blockchain data is stored locally in JSON files.
- There is no peer-to-peer network.
- Concurrent write operations are not supported.
- The account registry and waiting transaction queue are not independently audited by full chain verification.
- The simplified Proof of Stake selection mechanism is not suitable for production blockchain systems.
- Private wallet files must not be uploaded to GitHub.

## Conclusion

Assignment 2 extends the original blockchain with asymmetric encryption, digital signatures, accounts, UTXO transactions, and Proof of Stake consensus.

The implemented blockchain successfully passed 27 automated tests, detected four simulated attacks, and completed an experiment with 100 signed blocks.

This project demonstrates the fundamental principles of blockchain technology and transaction validation.

## Author

Amangeldin Sardar — SE-2511

prompts:report and part of readme only.
