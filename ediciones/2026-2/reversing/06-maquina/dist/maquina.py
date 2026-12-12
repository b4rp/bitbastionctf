#!/usr/bin/env python3
"""Validador de acceso del Club BitBastion. Si introduces la clave correcta, esa es la bandera."""
PROGRAMA = [('add', 7), ('xor', 60), ('rol', 3), ('add', 17)]
OBJETIVO = [188, 115, 75, 188, 179, 67, 75, 115, 99, 91, 6, 83, 179, 51, 19, 115, 91, 179, 227, 27, 115, 59, 75, 19, 179, 139, 227, 59, 147, 27, 147, 59, 67, 115, 187, 139, 147, 227, 187, 246, 75, 147, 227, 179, 227, 187, 246, 75, 147, 214]


def maquina(b):
    for op, k in PROGRAMA:
        if op == "add":
            b = (b + k) & 0xFF
        elif op == "xor":
            b ^= k
        elif op == "rol":
            b = ((b << k) | (b >> (8 - k))) & 0xFF
    return b


def verificar(clave):
    datos = clave.encode()
    return len(datos) == len(OBJETIVO) and all(maquina(c) == o for c, o in zip(datos, OBJETIVO))


if __name__ == "__main__":
    clave = input("Clave de acceso: ")
    print("Acceso concedido: esa es la bandera." if verificar(clave) else "Clave incorrecta.")
