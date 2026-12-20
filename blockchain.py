
import json
import os
import time

from my_hash import sha256
from merkle import merkle_root

DEFAULT_FILE = "chain.json"

def calculate_block_hash(header):
    header_text = json.dumps(
        header,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )

    return sha256(header_text)

class Blockchain:

    def __init__(self, filename="chain.json", miner="Miner1"):
        self.filename = filename
        self.miner = miner

        if not os.path.exists(self.filename):
            self.save_data({
                "blocks": [],
                "waiting": []
            })

        data = self.load_data()

        if len(data["blocks"]) == 0:
            self.create_genesis_block()

    def load_data(self):
        with open(self.filename, "r", encoding="utf-8") as file:
            return json.load(file)

    def save_data(self, data):
        temporary_file = self.filename + ".tmp"

        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=2,
                ensure_ascii=False
            )

        os.replace(temporary_file, self.filename)

    def create_genesis_block(self):

        data = self.load_data()

        records = ["Genesis block"]

        header = {
            "number": 0,
            "timestamp": int(time.time()),
            "previous_hash": "0" * 64,
            "merkle_root": merkle_root(records),
            "miner": "Genesis",
            "nonce": 0
        }

        block = {
            "header": header,
            "records": records,
            "hash": calculate_block_hash(header)
        }

        data["blocks"].append(block)

        self.save_data(data)

    def add_record(self, record):

        record = str(record).strip()

        if not record:
            raise ValueError("Record cannot be empty")

        data = self.load_data()

        data["waiting"].append(record)

        self.save_data(data)

    def get_waiting_records(self):

        data = self.load_data()

        return data["waiting"]

    def get_blocks(self):

        data = self.load_data()

        return data["blocks"]

    def save_mined_block(self, block):
        data = self.load_data()

        data["blocks"].append(block)
        data["waiting"] = []

        self.save_data(data)
