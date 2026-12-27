import unittest
import tempfile
import os
import copy

from rsa import generate_keys, encrypt, decrypt
from signature import sign, verify
from wallet import Wallet
from blockchain import Blockchain
from verification import verify_chain
from pos import choose_validator, get_stakes

from transaction import (
    create_transfer,
    validate_transaction,
    calculate_txid,
    sign_transaction
)


class TestRSA(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.public_key, cls.private_key = generate_keys()
        cls.other_public, cls.other_private = generate_keys()

    def test_key_size(self):
        self.assertGreaterEqual(
            self.public_key[1].bit_length(), 512
        )

    def test_encryption_decryption(self):
        message = "Hello Blockchain"

        encrypted = encrypt(message, self.public_key)
        decrypted = decrypt(encrypted, self.private_key)

        self.assertEqual(message, decrypted)

    def test_different_keys(self):
        self.assertNotEqual(
            self.public_key, self.other_public
        )

    def test_wrong_private_key(self):
        message = "Hello Blockchain"
        encrypted = encrypt(message, self.public_key)

        try:
            decrypted = decrypt(
                encrypted, self.other_private
            )
        except ValueError:
            return

        self.assertNotEqual(message, decrypted)

    def test_valid_signature(self):
        message = "Alice sends 30 coins"

        signature = sign(message, self.private_key)

        self.assertTrue(
            verify(message, signature, self.public_key)
        )

    def test_changed_message(self):
        signature = sign(
            "Alice sends 30 coins", self.private_key
        )

        self.assertFalse(
            verify(
                "Alice sends 300 coins",
                signature,
                self.public_key
            )
        )

    def test_wrong_public_key(self):
        message = "Hello Blockchain"

        signature = sign(message, self.private_key)

        self.assertFalse(
            verify(message, signature, self.other_public)
        )


class TestBlockchain(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

        self.wallet = Wallet(
            os.path.join(
                self.folder.name, "wallet.json"
            )
        )

        self.chain = Blockchain(
            os.path.join(
                self.folder.name, "chain_pos.json"
            ),
            self.wallet
        )

        self.chain.create_account("Alice")
        self.chain.create_account("Bob")
        self.chain.create_block()

    def test_genesis(self):
        block = self.chain.get_blocks()[0]

        self.assertEqual(block["index"], 0)
        self.assertIsNone(block["validator"])

        output = block["transactions"][0]["outputs"][0]

        self.assertEqual(output["amount"], 50)
        self.assertTrue(output["locked"])

    def test_faucet(self):
        self.assertEqual(
            self.chain.get_account_balance("Alice"),
            (100, 0)
        )

        self.assertEqual(
            self.chain.get_account_balance("Bob"),
            (100, 0)
        )

    def test_duplicate_account(self):
        with self.assertRaises(ValueError):
            self.chain.create_account("Alice")

    def test_transfer(self):
        self.chain.transfer("Alice", "Bob", 30)
        self.chain.create_block()

        self.assertEqual(
            self.chain.get_account_balance("Alice"),
            (70, 0)
        )

        self.assertEqual(
            self.chain.get_account_balance("Bob"),
            (130, 0)
        )

    def test_insufficient_balance(self):
        with self.assertRaises(ValueError):
            self.chain.transfer("Alice", "Bob", 500)

    def test_negative_amount(self):
        with self.assertRaises(ValueError):
            self.chain.transfer("Alice", "Bob", -10)

    def test_zero_amount(self):
        with self.assertRaises(ValueError):
            self.chain.transfer("Alice", "Bob", 0)

    def test_fractional_amount(self):
        with self.assertRaises(ValueError):
            self.chain.transfer("Alice", "Bob", 1.5)

    def test_double_spending(self):
        tx = create_transfer(
            self.wallet,
            "Alice",
            "Bob",
            30,
            self.chain.get_utxo()
        )

        self.chain.add_transaction(tx)

        with self.assertRaises(ValueError):
            self.chain.add_transaction(tx)

    def test_fake_signature(self):
        tx = create_transfer(
            self.wallet,
            "Alice",
            "Bob",
            30,
            self.chain.get_utxo()
        )

        tx["inputs"][0]["signature"] = 1

        valid, reason = validate_transaction(
            tx, self.chain.get_utxo()
        )

        self.assertFalse(valid)

    def test_invalid_output_amount(self):
        tx = create_transfer(
            self.wallet,
            "Alice",
            "Bob",
            30,
            self.chain.get_utxo()
        )

        tx["outputs"][0]["amount"] = 500
        tx["id"] = calculate_txid(tx)

        sign_transaction(
            tx, self.wallet.get_private_key("Alice")
        )

        valid, reason = validate_transaction(
            tx, self.chain.get_utxo()
        )

        self.assertFalse(valid)

    def test_stake(self):
        self.chain.stake("Bob", 50)
        self.chain.create_block()

        self.assertEqual(
            self.chain.get_account_balance("Bob"),
            (50, 50)
        )

    def test_locked_coins(self):
        self.chain.stake("Bob", 50)
        self.chain.create_block()

        with self.assertRaises(ValueError):
            self.chain.transfer("Bob", "Alice", 100)

    def test_unstake(self):
        self.chain.stake("Bob", 50)
        self.chain.create_block()

        self.chain.unstake("Bob", 20)
        self.chain.create_block()

        available, locked = (
            self.chain.get_account_balance("Bob")
        )

        self.assertEqual(locked, 30)

        # Bob may also receive a validator reward
        self.assertGreaterEqual(available, 70)

    def test_last_validator_unstake(self):
        with self.assertRaises(ValueError):
            self.chain.unstake("Victor", 50)

    def test_validator_selection(self):
        blocks = self.chain.get_blocks()

        validator = choose_validator(
            blocks[-1]["hash"],
            len(blocks),
            self.chain.get_utxo()
        )

        self.assertEqual(
            validator,
            self.wallet.get_address("Victor")
        )

    def test_validator_stakes(self):
        self.chain.stake("Alice", 30)
        self.chain.stake("Bob", 20)
        self.chain.create_block()

        stakes = get_stakes(self.chain.get_utxo())

        self.assertEqual(
            stakes[self.wallet.get_address("Victor")],
            50
        )

        self.assertEqual(
            stakes[self.wallet.get_address("Alice")],
            30
        )

        self.assertEqual(
            stakes[self.wallet.get_address("Bob")],
            20
        )

    def test_validator_reward(self):
        before, locked = (
            self.chain.get_account_balance("Victor")
        )

        self.chain.create_block()

        after, locked = (
            self.chain.get_account_balance("Victor")
        )

        self.assertEqual(after - before, 10)

    def test_valid_blockchain(self):
        valid, reason = verify_chain(
            self.chain.get_blocks()
        )

        self.assertTrue(valid, reason)

    def test_tampered_blockchain(self):
        blocks = copy.deepcopy(
            self.chain.get_blocks()
        )

        blocks[0]["transactions"][0]["outputs"][0]["amount"] = 999

        valid, reason = verify_chain(blocks)

        self.assertFalse(valid)


if __name__ == "__main__":
    unittest.main()