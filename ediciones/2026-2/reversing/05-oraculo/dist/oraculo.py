"""Uso: python oraculo.py "tu_intento". Devuelve cuántos caracteres iniciales coinciden
con el valor real, antes del primer error. Cuando coincidan todos, imprime CORRECTO."""
import sys

TABLA = [19, 55, 190, 239, 66, 153, 7, 90]
OBJETIVO = [81, 94, 202, 173, 35, 234, 115, 51, 124, 89, 197, 223, 48, 173, 100, 47, 127, 88, 225, 141, 59, 237, 52, 5, 39, 104, 220, 150, 54, 170, 88, 110, 102, 67, 142, 130, 118, 237, 54, 32, 39, 83, 142, 146]


def transformar(texto):
    return [ord(c) ^ TABLA[i % len(TABLA)] for i, c in enumerate(texto)]


def main():
    if len(sys.argv) != 2:
        print("uso: python oraculo.py <intento>")
        return
    valores = transformar(sys.argv[1])
    coincide = 0
    for a, b in zip(valores, OBJETIVO):
        if a != b:
            break
        coincide += 1
    if coincide == len(OBJETIVO) == len(valores):
        print("CORRECTO")
    else:
        print(f"coinciden {coincide} caracteres iniciales")


if __name__ == "__main__":
    main()
