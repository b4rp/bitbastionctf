"""Reto: cabeceras HTTP. El servidor cree lo que el cliente dice de sí mismo."""
import os

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_NAVEGADOR", "BitBastion{flag_de_prueba_local}")
NAVEGADOR = "BitNavegador"
INTRANET = "https://intranet.bitbastion.example/"
bp = Blueprint("navegador", __name__, url_prefix="/navegador")


def vista(contenido):
    return pagina("Solo socios", ventana("navegador", contenido), "navegador",
                  "Portal exclusivo del club.")


@bp.route("/")
def index():
    agente = request.headers.get("User-Agent", "")[:200]
    if NAVEGADOR not in agente:
        return vista("<div class='alert err'>Navegador no admitido.</div>"
                     f"<p>Este portal solo funciona con <code>{NAVEGADOR}/1.0</code>.</p>"
                     f"<p class='mut'>Tú te presentas como:</p><pre>{escape(agente) or '(nada)'}</pre>")
    origen = request.headers.get("Referer", "")[:200]
    if not origen.startswith(INTRANET):
        return vista("<div class='alert ok'>Navegador reconocido.</div>"
                     "<p>Pero solo se puede entrar siguiendo el enlace de la intranet:</p>"
                     f"<pre>{INTRANET}</pre><p class='mut'>Vienes desde:</p><pre>{escape(origen) or '(ningún sitio)'}</pre>")
    return vista(f"<p>Bienvenido, socio.</p><p>La flag es:<br><span class='flag'>{escape(FLAG)}</span></p>")
