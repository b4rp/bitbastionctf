"""Reto: SSRF (Server-Side Request Forgery). Un 'previsualizador de enlaces' trae la URL
que le pidas. Un filtro ingenuo bloquea 'localhost' y '127.0.0.1' literales, pero no las
formas alternativas de la IP de loopback (decimal, hex, octal, forma corta, ::1).
TODO SIMULADO: el servidor NO hace peticiones de red reales; interpreta la URL y devuelve
contenido ficticio. El servicio 'interno' con la flag solo se alcanza esquivando el filtro."""
import ipaddress
import os
from urllib.parse import urlparse

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_SSRF", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("ssrf", __name__, url_prefix="/ssrf")
BLOQUEADOS = ("localhost", "127.0.0.1")


def _pagina(titulo, cuerpo, reto, intro=""):
    return pagina(titulo, cuerpo, reto, intro)


def _a_ipv4(host):
    partes = host.split(".")

    def val(p):
        p = p.lower()
        if p.startswith("0x"):
            return int(p, 16)
        if p.startswith("0") and len(p) > 1:
            return int(p, 8)
        return int(p)
    nums = [val(p) for p in partes]
    if len(nums) == 1:
        n = nums[0]
    elif len(nums) == 2:
        n = (nums[0] << 24) | nums[1]
    elif len(nums) == 3:
        n = (nums[0] << 24) | (nums[1] << 16) | nums[2]
    elif len(nums) == 4:
        n = (nums[0] << 24) | (nums[1] << 16) | (nums[2] << 8) | nums[3]
    else:
        raise ValueError
    if not 0 <= n <= 0xFFFFFFFF:
        raise ValueError
    return ".".join(str((n >> s) & 0xFF) for s in (24, 16, 8, 0))


def es_interno(host):
    h = (host or "").strip().strip("[]").lower()
    if h in ("localhost", "ip6-localhost", "localhost.localdomain"):
        return True
    if h in ("::1", "0:0:0:0:0:0:0:1"):
        return True
    for cand in (lambda: ipaddress.ip_address(_a_ipv4(h)), lambda: ipaddress.ip_address(h)):
        try:
            ip = cand()
            return ip.is_loopback or ip.is_private or ip.is_link_local
        except Exception:
            continue
    return False


PANEL_INTERNO = ("<h3>Panel interno de administración</h3>"
                 "<p>Servicio accesible solo desde la red interna del club.</p>"
                 f"<p>token de administración: <span class='flag'>{escape(FLAG)}</span></p>")

FORM = ventana("previsualizar", """<form method="get" action="/ssrf/fetch">
  <label>URL a previsualizar<input name="url" placeholder="https://ejemplo.com" autocomplete="off" style="width:100%"></label>
  <button class="btn primary">Previsualizar</button>
</form>
<p class="mut">Por seguridad, el servicio no permite direcciones internas
(<code>localhost</code>, <code>127.0.0.1</code>).</p>""")


@bp.route("/")
def index():
    intro = ("Pega un enlace y el servidor lo visita por ti para mostrarte una vista previa. "
             "Hay un panel interno de administración escuchando en el propio servidor...")
    return _pagina("Previsualizador de enlaces", FORM, "ssrf", intro)


@bp.route("/fetch")
def fetch():
    url = request.args.get("url", "").strip()
    host = (urlparse(url).hostname or "").lower() if "://" in url else ""
    if not url or not host:
        cuerpo = ventana("vista previa", "<div class='alert err'>URL inválida. Usa http(s)://host/...</div>")
    elif host in BLOQUEADOS:
        cuerpo = ventana("vista previa", f"<div class='alert err'>Dominio interno bloqueado: "
                                         f"<b>{escape(host)}</b>.</div>")
    elif es_interno(host):
        cuerpo = ventana("vista previa", f"<div class='alert ok'>Respuesta de <b>{escape(host)}</b>:</div>"
                                         f"<div class='tarjeta'>{PANEL_INTERNO}</div>")
    else:
        cuerpo = ventana("vista previa", f"<div class='alert ok'>Vista previa de <b>{escape(host)}</b>:</div>"
                                         f"<div class='tarjeta'><h3>{escape(host)}</h3>"
                                         "<p>Sitio externo. (No hay nada interesante aquí.)</p></div>")
    return _pagina("Vista previa", cuerpo, "ssrf")
