
# Blockchain Technologies 1 — Assignment 1

## Project Description

This project is a simple Bitcoin-style blockchain implemented in Python from scratch.

It demonstrates the basic principles of blockchain technology, including SHA-256 hashing, Merkle Trees, block creation, Proof of Work mining, and blockchain verification.




## Features

### 1. SHA-256
A manual implementation of the SHA-256 hashing algorithm.

### 2. Merkle Tree
Creates Merkle Roots and Merkle Proofs to verify records.

### 3. Blockchain
Creates blocks and connects them using previous block hashes.

### 4. Mining
Uses the Proof of Work algorithm to find a valid nonce.

### 5. Verification
Checks block hashes, Merkle Roots, and blockchain integrity.

### 6. Console Client
Provides a menu for interacting with the blockchain.

## Technologies Used

- Python
- JSON
- SHA-256
- Merkle Tree
- Proof of Work

## Requirements

- Python 3.9 or newer
- No external libraries required

## How to Run

1. Download or clone the repository.
2. Open the project folder.
3. Run the following command:

```bash
python main.py
```

## How to Run Tests

```bash
python -m unittest discover -s tests -v
```

## Example Transaction

```text
Alice -> Bob: 30
Bob -> Carol: 20
Carol -> Alice: 10
```

prompts: not used. but some part of report only.

## Disclaimer

This project is created for educational purposes only.

It is not suitable for real financial transactions or production use.
