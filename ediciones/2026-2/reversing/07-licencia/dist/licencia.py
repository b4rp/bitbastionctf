#!/usr/bin/env python3
"""Activador de licencia del Club BitBastion. Con el usuario y su serial correcto, muestra la bandera."""
USUARIO = "club2026"
FLAG_CIFRADA = b"q+AwLEFPY]9^PTQWWiW'Yj^S@PW_\x1dTj]W@M_A\x1dQPAiGJCR0\\ZP"


def serial(u):
    s = 0
    for i, c in enumerate(u):
        s = (s * 31 + ord(c) * (i + 1)) & 0xFFFFFFFF
    h = f"{s:08X}"
    return f"{h[:4]}-{h[4:]}"


def activar(usuario, sr):
    if sr != serial(usuario):
        return None
    clave = sr.encode()
    return bytes(b ^ clave[i % len(clave)] for i, b in enumerate(FLAG_CIFRADA)).decode()


if __name__ == "__main__":
    u = input("Usuario: ")
    s = input("Serial: ")
    r = activar(u, s)
    print("Bandera: " + r if r else "Serial invalido.")
