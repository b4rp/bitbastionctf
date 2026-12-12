"""Reto: XSS almacenado. El libro de visitas guarda comentarios y los muestra SIN escapar.
Un administrador SIMULADO (cookie de sesión = FLAG) revisa el muro: si algún comentario
ejecutaría JavaScript, su cookie se filtra. La 'ejecución' se decide por análisis del HTML."""
import os
import re

from flask import Blueprint, redirect, request

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_ALMACENADO", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("almacenado", __name__, url_prefix="/almacenado")
COMENTARIOS = []


def ejecuta(html):
    return bool(re.search(r"<script\b", html, re.I) or re.search(r"[\s/]on\w+\s*=", html, re.I))


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        c = request.form.get("comentario", "")[:500]
        if c:
            COMENTARIOS.append(c)
        return redirect("/almacenado/")
    lista = "".join(f"<div class='tarjeta'>{c}</div>" for c in COMENTARIOS[-20:]) \
        or "<p class='mut'>Todavía no hay comentarios.</p>"
    cuerpo = ventana("muro", f"""<form method="post" action="/almacenado/">
      <label>Deja un comentario
        <textarea name="comentario" rows="3" style="width:100%"></textarea></label>
      <button class="btn primary">Publicar</button>
    </form>
    <h3>Comentarios</h3>{lista}
    <p class="mut"><a href="/almacenado/revisar">Pedir al administrador que revise el muro</a></p>""")
    return pagina("Libro de visitas", cuerpo, "almacenado",
                  "Deja un comentario para el club. El administrador revisa el muro de vez en cuando...")


@bp.route("/revisar")
def revisar():
    if any(ejecuta(c) for c in COMENTARIOS):
        cuerpo = ventana("revisión", "<div class='alert ok'>El administrador revisó el muro y uno de los "
                         "comentarios ejecutó código en su sesión, filtrando su cookie:</div>"
                         f"<span class='flag'>{FLAG}</span>")
    else:
        cuerpo = ventana("revisión", "<div class='alert err'>El administrador revisó el muro. Todo en "
                         "orden: ningún comentario ejecutó código.</div>")
    return pagina("Revisión del administrador", cuerpo, "almacenado")
