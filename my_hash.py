
_MASK = 0xffffffff

_K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5,
    0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc,
    0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7,
    0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3,
    0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5,
    0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
]

_INITIAL = [
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
]


def _rotr(value, amount):
    return ((value >> amount) | (value << (32 - amount))) & _MASK


def sha256(data):
    if isinstance(data, str):
        data = data.encode("utf-8")

    message = bytearray(data)
    bit_length = len(message) * 8

    message.append(0x80)

    while len(message) % 64 != 56:
        message.append(0)

    message.extend(bit_length.to_bytes(8, "big"))

    state = _INITIAL[:]

    for offset in range(0, len(message), 64):
        chunk = message[offset:offset + 64]
        words = []

        for i in range(16):
            start = i * 4
            words.append(
                int.from_bytes(chunk[start:start + 4], "big")
            )

        for i in range(16, 64):
            s0 = (
                _rotr(words[i - 15], 7)
                ^ _rotr(words[i - 15], 18)
                ^ (words[i - 15] >> 3)
            )

            s1 = (
                _rotr(words[i - 2], 17)
                ^ _rotr(words[i - 2], 19)
                ^ (words[i - 2] >> 10)
            )

            words.append(
                (words[i - 16] + s0 + words[i - 7] + s1) & _MASK
            )

        a, b, c, d, e, f, g, h = state

        for i in range(64):
            big1 = (
                _rotr(e, 6)
                ^ _rotr(e, 11)
                ^ _rotr(e, 25)
            )

            choose = (e & f) ^ ((~e) & g)

            temp1 = (
                h + big1 + choose + _K[i] + words[i]
            ) & _MASK

            big0 = (
                _rotr(a, 2)
                ^ _rotr(a, 13)
                ^ _rotr(a, 22)
            )

            majority = (a & b) ^ (a & c) ^ (b & c)

            temp2 = (big0 + majority) & _MASK

            h = g
            g = f
            f = e
            e = (d + temp1) & _MASK
            d = c
            c = b
            b = a
            a = (temp1 + temp2) & _MASK

        state = [
            (x + y) & _MASK
            for x, y in zip(
                state, [a, b, c, d, e, f, g, h]
            )
        ]

    return "".join(f"{value:08x}" for value in state)


def avalanche_effect(first, second):
    hash1 = int(sha256(first), 16)
    hash2 = int(sha256(second), 16)

    return (hash1 ^ hash2).bit_count()
