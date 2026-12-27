import random


# Modular exponentiation
def mod_exp(base, exponent, modulus):
    result = 1
    base = base % modulus

    while exponent > 0:
        if exponent % 2 == 1:
            result = (result * base) % modulus

        exponent = exponent // 2
        base = (base * base) % modulus

    return result


# Euclidean algorithm
def gcd(a, b):
    while b != 0:
        a, b = b, a % b

    return a


# Extended Euclidean algorithm
def extended_gcd(a, b):
    if b == 0:
        return a, 1, 0

    g, x, y = extended_gcd(b, a % b)

    return g, y, x - (a // b) * y


# Modular inverse
def mod_inverse(e, phi):
    g, x, y = extended_gcd(e, phi)

    if g != 1:
        raise ValueError("Inverse does not exist")

    return x % phi


# Miller-Rabin primality test
def is_prime(n, rounds=40):
    if n < 2:
        return False

    if n == 2 or n == 3:
        return True

    if n % 2 == 0:
        return False

    d = n - 1
    s = 0

    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(rounds):
        a = random.SystemRandom().randrange(2, n - 1)
        x = mod_exp(a, d, n)

        if x == 1 or x == n - 1:
            continue

        for _ in range(s - 1):
            x = (x * x) % n

            if x == n - 1:
                break
        else:
            return False

    return True


# Generate a prime number
def generate_prime(bits):
    rng = random.SystemRandom()

    while True:
        number = rng.getrandbits(bits)

        number |= (1 << (bits - 1))
        number |= 1

        if is_prime(number):
            return number


# Generate RSA keys
def generate_keys(bits=512):
    if bits < 512:
        raise ValueError("Key size must be at least 512 bits")

    e = 65537

    while True:
        p = generate_prime(bits // 2)
        q = generate_prime(bits - bits // 2)

        if p == q:
            continue

        n = p * q
        phi = (p - 1) * (q - 1)

        if n.bit_length() < bits:
            continue

        if gcd(e, phi) == 1:
            break

    d = mod_inverse(e, phi)

    public_key = (e, n)
    private_key = (d, n)

    return public_key, private_key


# Encrypt a message
def encrypt(message, public_key):
    e, n = public_key
    data = message.encode("utf-8")

    ciphertext = []

    for byte in data:
        encrypted = mod_exp(byte, e, n)
        ciphertext.append(encrypted)

    return ciphertext


# Decrypt a message
def decrypt(ciphertext, private_key):
    d, n = private_key

    result = []

    for number in ciphertext:
        if not 0 <= number < n:
            raise ValueError("Invalid ciphertext")

        decrypted = mod_exp(number, d, n)

        if not 0 <= decrypted <= 255:
            raise ValueError("Wrong key or invalid ciphertext")

        result.append(decrypted)

    return bytes(result).decode("utf-8")


# Demonstration
if __name__ == "__main__":
    public_key, private_key = generate_keys()

    message = "Hello Blockchain"

    encrypted = encrypt(message, public_key)
    decrypted = decrypt(encrypted, private_key)

    print("Public key:", public_key)
    print("Private key:", private_key)
    print("Key size:", public_key[1].bit_length())
    print("Original message:", message)
    print("Encrypted message:", encrypted)
    print("Decrypted message:", decrypted)
    print("Correct:", message == decrypted)