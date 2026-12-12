"""Reto: path traversal con un filtro ingenuo. El sistema de archivos es un diccionario."""
import os
import posixpath

from flask import Blueprint, request, url_for
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_ARCHIVOS", "BitBastion{flag_de_prueba_local}")
BASE = "/srv/club/publico"
ARCHIVOS = {
    f"{BASE}/bienvenida.txt": "¡Bienvenido al repositorio de documentos del club!\n",
    f"{BASE}/horarios.txt": "Reuniones: jueves 17:00, laboratorio 3.\n",
    f"{BASE}/novedades.txt": ("Orden en la casa: las actas reservadas y la flag ya no están en publico/.\n"
                              "Se movieron a la carpeta privado/, justo al lado. Desde la web no se puede\n"
                              "llegar: el programador filtra los \"../\".\n"),
    "/srv/club/privado/flag.txt": FLAG + "\n",
    "/srv/club/privado/actas.txt": "Acta 7: confiamos plenamente en nuestro filtro.\n",
}
bp = Blueprint("archivos", __name__, url_prefix="/archivos")


def vista(contenido):
    return pagina("Documentos", contenido, "archivos", "Descarga los documentos públicos del club.")


@bp.route("/")
def index():
    lista = "".join(f"<li><a href='{url_for('archivos.ver', archivo=r.rsplit('/', 1)[1])}'>{r.rsplit('/', 1)[1]}</a></li>"
                    for r in ARCHIVOS if r.startswith(BASE))
    return vista(ventana("publico", f"<h2>Documentos públicos</h2><ul class='archivos'>{lista}</ul>"))


@bp.route("/ver")
def ver():
    pedido = request.args.get("archivo", "")[:200]
    limpio = pedido.replace("../", "").lstrip("/")      # BUG: una sola pasada; "....//" sobrevive como "../"
    ruta = posixpath.normpath(posixpath.join(BASE, limpio))
    volver = f"<p><a href='{url_for('archivos.index')}'>← Volver</a></p>"
    if ruta not in ARCHIVOS:
        return vista(ventana("error", f"<div class='alert err'>Archivo no encontrado.</div>"
                             f"<p class='mut'>Se buscó:</p><pre>{escape(BASE + '/' + limpio)}</pre>{volver}")), 404
    return vista(ventana(posixpath.basename(ruta), f"<pre>{escape(ARCHIVOS[ruta])}</pre>{volver}"))
