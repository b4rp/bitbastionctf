"""Reto: inyección de comandos. El "shell" es de mentira: unas pocas órdenes sobre un diccionario.

Aquí no se usa os.system, subprocess ni eval: nada de lo que escriba el jugador se ejecuta de verdad.
"""
import os
import posixpath
import re

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_DIAGNOSTICO", "BitBastion{flag_de_prueba_local}")
INICIO = "/app"
ARCHIVOS = {
    "/app/diagnostico.sh": '#!/bin/sh\n# TODO: validar bien la entrada. De momento solo quito los ";"\nping -c 1 $HOST\n',
    "/app/notas.txt": "La bóveda está en esta misma carpeta. Nadie podrá abrirla desde un formulario de ping.\n",
    "/app/boveda/flag.txt": FLAG + "\n",
}
DIRECTORIOS = {"/", "/app", "/app/boveda"}
bp = Blueprint("diagnostico", __name__, url_prefix="/diagnostico")


def hijos(carpeta):
    return sorted({posixpath.basename(r) for r in list(ARCHIVOS) + list(DIRECTORIOS)
                   if r != "/" and posixpath.dirname(r) == carpeta})


def orden(linea, carpeta):
    """Ejecuta una orden simulada. Devuelve (salida, carpeta actual)."""
    partes = linea.replace('"', "").replace("'", "").split()
    if not partes:
        return "", carpeta
    nombre, args = partes[0], [a for a in partes[1:] if not a.startswith("-")]
    ruta = posixpath.normpath(posixpath.join(carpeta, args[0])) if args else carpeta
    if nombre == "ls":
        if ruta in DIRECTORIOS:
            return "  ".join(hijos(ruta)) + "\n", carpeta
        return (args[0] + "\n" if ruta in ARCHIVOS else f"ls: {ruta}: no existe\n"), carpeta
    if nombre == "cd":
        return ("", ruta) if ruta in DIRECTORIOS else (f"cd: {ruta}: no es un directorio\n", carpeta)
    if nombre == "cat":
        salida = ""
        for a in args:
            r = posixpath.normpath(posixpath.join(carpeta, a))
            salida += ARCHIVOS.get(r, f"cat: {a}: " + ("es un directorio\n" if r in DIRECTORIOS else "no existe\n"))
        return salida, carpeta
    fijas = {"pwd": carpeta, "whoami": "diagnostico", "id": "uid=1001(diagnostico) gid=1001(diagnostico)",
             "echo": " ".join(partes[1:])}
    if nombre in fijas:
        return fijas[nombre] + "\n", carpeta
    return f"sh: {nombre}: comando no encontrado\n", carpeta


def terminal(entrada):
    destino, *resto = re.split(r"&&|\|\||\||&|\n", entrada)
    destino = destino.strip()
    if re.fullmatch(r"[A-Za-z0-9.-]{1,60}", destino) and ("." in destino or destino == "localhost"):
        salida = f"PING {destino}: 56 bytes de datos\n64 bytes de {destino}: icmp_seq=1 ttl=64 tiempo=0.4 ms\n"
    else:
        salida = f"ping: {destino}: nombre o servicio desconocido\n"
    carpeta = INICIO
    for linea in resto[:5]:
        texto, carpeta = orden(linea.strip(), carpeta)
        salida += texto
    return salida


@bp.route("/", methods=["GET", "POST"])
def index():
    contenido = ("<form method='post'><label>equipo o IP a comprobar"
                 "<input name='host' placeholder='127.0.0.1' maxlength='100' autocomplete='off'></label>"
                 "<button class='btn primary'>Hacer ping</button></form>")
    resultado = ""
    if request.method == "POST":
        host = request.form.get("host", "")[:100].replace("\r", "")
        if ";" in host:
            resultado = "<div class='alert err'>Carácter no permitido: <code>;</code></div>"
        else:
            resultado = ventana("salida", f"<pre>$ ping -c 1 {escape(host)}\n{escape(terminal(host))}</pre>")
    return pagina("Diagnóstico de red", ventana("diagnostico", contenido) + resultado, "diagnostico",
                  "Herramienta interna para comprobar si un equipo responde.")
