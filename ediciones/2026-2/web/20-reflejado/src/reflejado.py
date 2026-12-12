"""Reto: XSS reflejado. El buscador refleja tu texto SIN escaparlo. Un filtro ingenuo quita
'<script>' en minúsculas, pero no los manejadores de eventos (onerror, onload) ni el cambio de
mayúsculas. Un 'administrador' SIMULADO (cookie de sesión = FLAG) abre la URL que le reportes:
si tu payload ejecutaría JavaScript, su cookie se filtra. No hay navegador real: la 'ejecución'
se decide por análisis del HTML reflejado."""
import os
import re
from urllib.parse import unquote_plus

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_REFLEJADO", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("reflejado", __name__, url_prefix="/reflejado")


def filtrar(q):
    return q.replace("<script>", "").replace("</script>", "")   # filtro ingenuo


def ejecuta(html):
    # ¿queda un contexto de script vivo? etiqueta <script (p.ej. con mayúsculas) o un manejador on***=
    return bool(re.search(r"<script\b", html, re.I) or re.search(r"[\s/]on\w+\s*=", html, re.I))


@bp.route("/")
def index():
    q = request.args.get("q", "")
    reflejado = filtrar(q)
    cuerpo = ventana("buscador", f"""<form method="get" action="/reflejado/">
      <label>Buscar en el club<input name="q" value="{escape(q)}" autocomplete="off" style="width:100%"></label>
      <button class="btn primary">Buscar</button>
    </form>
    <p>Resultados para: {reflejado}</p>""")   # <-- reflejado SIN escapar: aquí está el XSS
    intro = ("Busca algo. Si logras ejecutar JavaScript, repórtale la URL al administrador en "
             "<code>/reflejado/reportar?url=...</code>: su navegador la abrirá con su sesión.")
    return pagina("Buscador del club", cuerpo, "reflejado", intro)


@bp.route("/reportar")
def reportar():
    url = request.args.get("url", "")
    m = re.search(r"[?&]q=([^&#]*)", url)
    reflejado = filtrar(unquote_plus(m.group(1))) if m else ""
    if "/reflejado/" in url and ejecuta(reflejado):
        cuerpo = ventana("reporte", "<div class='alert ok'>El administrador abrió tu enlace y tu "
                         "script se ejecutó en su sesión. Robaste su cookie:</div>"
                         f"<span class='flag'>{escape(FLAG)}</span>")
    else:
        cuerpo = ventana("reporte", "<div class='alert err'>El administrador abrió el enlace, pero tu "
                         "payload no ejecutó ningún código. Sigue intentando.</div>")
    return pagina("Reporte al administrador", cuerpo, "reflejado")
