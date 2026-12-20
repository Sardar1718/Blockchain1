
import unittest
import tempfile
import os

from my_hash import sha256
from merkle import merkle_root, merkle_proof, verify_merkle_proof
from blockchain import Blockchain
from mining import mine_block
from verification import verify_blockchain


class BlockchainTests(unittest.TestCase):

    def test_sha256(self):
        result = sha256("abc")

        expected = (
            "ba7816bf8f01cfea414140de5dae2223"
            "b00361a396177a9cb410ff61f20015ad"
        )

        self.assertEqual(result, expected)

    def test_merkle_root(self):
        records = ["a", "b", "c"]

        root = merkle_root(records)

        self.assertEqual(
            root,
            "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38"
        )

    def test_merkle_proof(self):
        records = ["a", "b", "c"]

        root = merkle_root(records)

        proof = merkle_proof(records, 1)

        result = verify_merkle_proof(
            "b",
            proof,
            root
        )

        self.assertTrue(result)

    def test_blockchain_creation(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "chain.json")

            chain = Blockchain(filename, "TestMiner")

            self.assertEqual(len(chain.get_blocks()), 1)

    def test_add_record(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "chain.json")

            chain = Blockchain(filename, "TestMiner")

            chain.add_record("Alice -> Bob: 30")

            self.assertEqual(
                len(chain.get_waiting_records()),
                1
            )

    def test_mining(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "chain.json")

            chain = Blockchain(filename, "TestMiner")

            chain.add_record("Alice -> Bob: 30")

            block = mine_block(
                chain.get_blocks(),
                chain.get_waiting_records(),
                "TestMiner"
            )

            chain.save_mined_block(block)

            self.assertEqual(len(chain.get_blocks()), 2)

    def test_blockchain_verification(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "chain.json")

            chain = Blockchain(filename, "TestMiner")

            chain.add_record("Alice -> Bob: 30")

            block = mine_block(
                chain.get_blocks(),
                chain.get_waiting_records(),
                "TestMiner"
            )

            chain.save_mined_block(block)

            valid, message = verify_blockchain(
                chain.get_blocks()
            )

            self.assertTrue(valid, message)


if __name__ == "__main__":
    unittest.main()
