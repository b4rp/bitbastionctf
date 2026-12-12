# Script usado para cifrar la flag
KEY = b"?????"  # 5 bytes. ¡Secreta!
# Flag de prueba que usé antes de cifrar la de verdad: BitBastion{x0r_d3_pru3b4}

def xor(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

flag = open("flag.txt", "rb").read().strip()
print(xor(flag, KEY).hex())
