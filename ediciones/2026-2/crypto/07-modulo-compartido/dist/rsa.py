from Crypto.PublicKey import RSA

# Ambos servidores arrancan de la misma imagen de VM clonada y generan sus llaves RSA
# justo al primer arranque, cuando el pool de entropía del sistema casi no tiene datos.
# TODO: mover la generación de llaves a un paso posterior al primer arranque.
clave = RSA.generate(2048, e=65537)
print(f"n = {clave.n}")
print(f"e = {clave.e}")
