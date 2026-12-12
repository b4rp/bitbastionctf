from Crypto.Util.number import getPrime, bytes_to_long

e = 3
# TODO: quitar la flag de ejemplo antes de publicar -> BitBastion{rs4_c0n_3_p3qu3n0}
p, q = getPrime(1024), getPrime(1024)
n = p * q

m = bytes_to_long(open("flag.txt", "rb").read().strip())
c = pow(m, e, n)

print(f"n = {n}")
print(f"e = {e}")
print(f"c = {c}")
