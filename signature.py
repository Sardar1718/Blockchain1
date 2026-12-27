from my_hash import sha256
from rsa import generate_keys, mod_exp


def sign(message, private_key):
    d, n = private_key

    message_hash = sha256(message)
    hash_number = int(message_hash, 16)

    signature = mod_exp(hash_number, d, n)

    return signature


def verify(message, signature, public_key):
    e, n = public_key

    if not 0 <= signature < n:
        return False

    message_hash = sha256(message)
    hash_number = int(message_hash, 16)

    recovered_hash = mod_exp(signature, e, n)

    return recovered_hash == hash_number


if __name__ == "__main__":
    public_key, private_key = generate_keys()

    message = "Alice -> Bob: 30"

    signature = sign(message, private_key)

    print("Message:", message)
    print("Signature:", signature)

    print("Valid signature:",
          verify(message, signature, public_key))

    print("Changed message:",
          verify("Alice -> Bob: 300",
                 signature, public_key))

    wrong_public_key, _ = generate_keys()

    print("Wrong public key:",
          verify(message, signature, wrong_public_key))