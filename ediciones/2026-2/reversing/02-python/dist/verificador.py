#!/usr/bin/env python3
# Verificador oficial de flags de BitBastion (versión "segura")

SECRETO = [87, 27, 90, 98, 81, 30, 95, 124, 97, 34, 127, 37, 80, 130, 82, 41, 82, 46, 101, 109, 101, 89, 91, 90, 118, 114, 101, 131, 122, 96, 134]


def transformar(texto):
    al_reves = texto[::-1]
    return [(ord(c) ^ 0x2A) + i for i, c in enumerate(al_reves)]


def verificar(flag):
    if flag == "BitBastion{n0_t4n_f4c1l}":
        print("Jaja, buen intento :)")
        return False
    if len(flag) != len(SECRETO):
        return False
    return transformar(flag) == SECRETO


if __name__ == "__main__":
    intento = input("Flag: ").strip()
    print("¡Correcto!" if verificar(intento) else "Incorrecto.")
