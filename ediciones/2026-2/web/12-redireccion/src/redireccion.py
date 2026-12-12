"""Reto: redirección abierta. El "filtro de seguridad" comprueba la URL por SUBCADENA,
no el dominio real, así que basta con colar el texto permitido en cualquier parte."""
import os
from urllib.parse import urlparse

from flask import Blueprint, redirect, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_REDIRECCION", "BitBastion{flag_de_prueba_local}")
CLUB = "bitbastion.club"
bp = Blueprint("redireccion", __name__, url_prefix="/redireccion")


def permitido(url):
    # "Seguridad": solo dejamos salir hacia el club. (Filtro por subcadena: ingenuo.)
    return CLUB in url


@bp.route("/")
def index():
    enlaces = ("<p>El portal del club te devuelve a casa de forma «segura».</p>"
               "<ul class='lista'>"
               f"<li><a href='/redireccion/ir?a=https://www.{CLUB}/'>Ir a la web del club</a></li>"
               f"<li><a href='/redireccion/ir?a=https://foro.{CLUB}/'>Ir al foro</a></li>"
               "</ul>"
               "<form method='get' action='/redireccion/ir'>"
               "<label>¿A dónde quieres ir?<input name='a' placeholder='https://www.bitbastion.club/'></label>"
               "<button class='btn sm'>Salir</button></form>")
    intro = (f"Por seguridad, este portal solo redirige a {CLUB}. "
             "Si logras que mande a un visitante FUERA del club, habrás ganado.")
    return pagina("Salida segura", ventana("redireccion", enlaces), "redireccion", intro)


@bp.route("/ir")
def ir():
    destino = request.args.get("a", "")
    if not permitido(destino):
        cuerpo = ventana("bloqueado",
                         f"<div class='alert err'>Solo redirijo a <code>{escape(CLUB)}</code>.</div>"
                         "<p><a href='/redireccion/'>← Volver</a></p>")
        return pagina("Bloqueado", cuerpo, "redireccion"), 400
    host = (urlparse(destino).hostname or "").lower()
    externo = bool(host) and host != CLUB and not host.endswith("." + CLUB)
    if externo:
        cuerpo = ventana("fuera",
                         f"<p>Acabas de redirigir a un visitante hacia <code>{escape(host)}</code>, "
                         "fuera del club. El filtro miraba la URL por subcadena, no el dominio real.</p>"
                         f"<span class='flag'>{escape(FLAG)}</span>")
        return pagina("Redirección abierta", cuerpo, "redireccion")
    return redirect(destino)
