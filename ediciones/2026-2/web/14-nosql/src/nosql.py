"""Reto: inyección NoSQL. La API de login acepta JSON y construye la consulta con lo que
mandes; si cuelas un operador tipo Mongo ($ne, $gt...) te saltas la contraseña.
Todo en memoria: no hay Mongo real, solo un emparejador seguro (sin eval)."""
import os
import re
import secrets

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_NOSQL", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("nosql", __name__, url_prefix="/nosql")

USUARIOS = [
    {"usuario": "admin", "clave": secrets.token_hex(24)},     # contraseña secreta, imposible de adivinar
    {"usuario": "recluta", "clave": "recluta2026"},
    {"usuario": "invitado", "clave": "invitado"},
]
OPS = {"$ne", "$eq", "$gt", "$lt", "$in", "$regex"}


def coincide(doc, consulta):
    """Emparejador estilo Mongo (seguro). Un valor dict se interpreta como operadores."""
    for campo, cond in consulta.items():
        val = doc.get(campo)
        if isinstance(cond, dict):
            for op, arg in cond.items():
                if op not in OPS:
                    return False                       # operador desconocido: no coincide
                if op == "$ne" and val == arg:
                    return False
                if op == "$eq" and val != arg:
                    return False
                if op == "$gt" and not (val is not None and str(val) > str(arg)):
                    return False
                if op == "$lt" and not (val is not None and str(val) < str(arg)):
                    return False
                if op == "$in" and val not in (arg if isinstance(arg, list) else [arg]):
                    return False
                if op == "$regex" and not (isinstance(val, str) and re.search(str(arg)[:200], val)):
                    return False
        elif val != cond:
            return False
    return True


def buscar(consulta):
    return next((u for u in USUARIOS if coincide(u, consulta)), None)


FORM = ventana("acceso", """<form method="post" action="/nosql/login">
  <label>usuario<input name="usuario" placeholder="usuario" autocomplete="off"></label>
  <label>contraseña<input name="clave" type="password" placeholder="contraseña"></label>
  <button class="btn primary block">Entrar</button>
</form>
<p class="mut">La API de acceso también acepta <code>POST /nosql/login</code> con cuerpo
<code>application/json</code>: <code>{"usuario":"...","clave":"..."}</code>.</p>""")


@bp.route("/")
def index():
    intro = ("El portal usa una base de datos de documentos. Solo la cuenta "
             "<code>admin</code> ve la flag, y su contraseña es aleatoria.")
    return pagina("Acceso del club", FORM, "nosql", intro)


@bp.route("/login", methods=["POST"])
def login():
    if request.is_json:
        datos = request.get_json(silent=True) or {}
        consulta = {"usuario": datos.get("usuario"), "clave": datos.get("clave")}
    else:
        consulta = {"usuario": request.form.get("usuario", ""), "clave": request.form.get("clave", "")}
    u = buscar(consulta)
    if u and u["usuario"] == "admin":
        cuerpo = ventana("admin", f"<p>Bienvenido, <b>admin</b>.</p><span class='flag'>{escape(FLAG)}</span>")
        return pagina("Acceso concedido", cuerpo, "nosql")
    if u:
        cuerpo = ventana("acceso", f"<p>Hola, <b>{escape(u['usuario'])}</b>. Aquí no hay flag; "
                                   "solo <code>admin</code> la ve.</p><p><a href='/nosql/'>← Volver</a></p>")
        return pagina("Acceso concedido", cuerpo, "nosql")
    cuerpo = ventana("denegado", "<div class='alert err'>Usuario o contraseña incorrectos.</div>"
                                 "<p><a href='/nosql/'>← Volver</a></p>")
    return pagina("Acceso denegado", cuerpo, "nosql"), 401
