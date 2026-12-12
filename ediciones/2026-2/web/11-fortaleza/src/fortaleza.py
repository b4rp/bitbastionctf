"""Reto: La Fortaleza. Varias murallas encadenadas; cada una se abre con la anterior,
y solo la última entrega la flag. Reutiliza, en el mismo servidor, las piezas ya usadas
en otros retos (SQL de solo lectura, JWT propio, path traversal, SSRF y SSTI simulados):
aquí lo nuevo es que hay que encadenarlas, no cada técnica por separado.
"""
import os

from flask import Blueprint, request
from markupsafe import escape

import fortaleza_acceso as acceso
import fortaleza_basedatos as basedatos
import fortaleza_mensajero as mensajero
from marco import pagina, ventana

FLAG = mensajero.FLAG
bp = Blueprint("fortaleza", __name__, url_prefix="/fortaleza")

APP_JS = """// La Fortaleza: panel del centinela.
// Tablón de anuncios: /fortaleza/tablon?q=
console.log("Centinela listo. Consulta el tablón si buscas algo.");
"""
ESTANDARTE = acceso.ARCHIVOS["/fortaleza/publico/estandarte.txt"].decode()


def vista(titulo, cuerpo, intro="", estado=200):
    return pagina(titulo, cuerpo, "fortaleza", intro), estado


def pase_actual():
    return acceso.leer_pase(request.cookies.get("fortaleza", ""))


@bp.route("/")
def index():
    cuerpo = ventana("entrada", """<p>Bienvenido al patio de la Fortaleza. El tablón de anuncios está
abierto a cualquiera; la guardia solo deja pasar a quien tenga un pase válido.</p>
<form action="estatico/app.js" style="display:none"></form>""")
    cuerpo += ventana("tablon", f"""<h2>Tablón de anuncios</h2>
<form method="get" action="tablon"><label>buscar
<input name="q" placeholder="reunión, ronda..." autocomplete="off"></label>
<button class="btn primary">Buscar</button></form>""")
    cuerpo += ventana("acceso", """<h2>Acceso de la guardia</h2>
<form method="post" action="acceso"><label>usuario<input name="usuario" autocomplete="off"></label>
<label>clave<input name="clave" type="password"></label>
<button class="btn primary">Entrar</button></form>""")
    return vista("La Fortaleza", cuerpo, "Un reto, varias murallas: cada una se abre con la anterior.")


@bp.route("/estatico/app.js")
def estatico_js():
    return APP_JS, 200, {"Content-Type": "application/javascript"}


@bp.route("/publico/estandarte.txt")
def estandarte():
    return ESTANDARTE, 200, {"Content-Type": "text/plain; charset=utf-8"}


@bp.route("/tablon")
def tablon():
    q = request.args.get("q", "")
    filas, bloqueada = basedatos.buscar(q)
    if bloqueada:
        cuerpo = ventana("tablon", "<div class='alert err'>Esa búsqueda queda bloqueada.</div>")
        return vista("Tablón de anuncios", cuerpo)
    if not filas:
        lista = "<p class='mut'>Sin resultados.</p>"
    else:
        lista = "<ul class='archivos'>" + "".join(
            f"<li><b>{escape(str(a))}</b> — {escape(str(b))}</li>" for a, b in filas) + "</ul>"
    cuerpo = ventana("tablon", f"<h2>Tablón de anuncios</h2>{lista}")
    return vista("Tablón de anuncios", cuerpo)


@bp.route("/acceso", methods=["POST"])
def acceso_post():
    usuario = request.form.get("usuario", "")[:60]
    clave = request.form.get("clave", "")[:200]
    rango = basedatos.comprobar_acceso(usuario, clave)
    if not rango:
        cuerpo = ventana("acceso", "<div class='alert err'>Usuario o clave incorrectos.</div>")
        return vista("Acceso denegado", cuerpo, estado=401)
    resp, _ = vista("Acceso concedido", ventana("acceso",
                    f"<p>Bienvenido, <b>{escape(usuario)}</b>. Tu rango: <b>{escape(rango)}</b>.</p>"
                    "<p><a href='guardia'>Entrar a la guardia →</a></p>"))
    from flask import make_response
    r = make_response(resp)
    r.set_cookie("fortaleza", acceso.crear_pase(usuario, rango), path="/fortaleza", samesite="Lax")
    return r


@bp.route("/guardia")
def guardia():
    pase = pase_actual()
    if not pase:
        return vista("Guardia", ventana("guardia", "<div class='alert err'>Necesitas un pase válido. "
                     "<a href='./'>Volver a entrar</a>.</div>"), estado=401)
    rango = str(pase.get("rango", ""))
    cuerpo = ventana("guardia", f"<p>Pase de <b>{escape(str(pase.get('usuario', '?')))}</b>, "
                     f"rango <b>{escape(rango)}</b>.</p>")
    if rango == "capitan":
        cuerpo += ventana("mensajero", """<h2>Mensajero</h2>
<p>Solo los capitanes pueden despachar al Mensajero a revisar la red interna.</p>
<form method="post" action="mensajero"><label>URL interna
<input name="url" placeholder="http://..." autocomplete="off"></label>
<button class="btn primary">Enviar</button></form>""")
    else:
        cuerpo += "<p class='mut'>Esta ronda no tiene más tareas para tu rango.</p>"
    return vista("Guardia", cuerpo)


@bp.route("/mensajero", methods=["POST"])
def mensajero_post():
    pase = pase_actual()
    if not pase or pase.get("rango") != "capitan":
        return vista("Mensajero", ventana("mensajero",
                     "<div class='alert err'>Solo un capitán puede usar al Mensajero.</div>"), estado=403)
    texto, _ = mensajero.enviar(request.form.get("url", ""))
    cuerpo = ventana("mensajero", f"<h2>Respuesta del Mensajero</h2><pre>{escape(texto)}</pre>")
    return vista("Mensajero", cuerpo)
