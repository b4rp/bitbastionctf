"""Reto: asignación masiva (mass assignment). Al guardar el perfil, el servidor acepta
TODOS los campos que mandes en el formulario, incluido 'rol', que debería forzar él."""
import hashlib
import hmac
import json
import os
from base64 import urlsafe_b64decode as b64d, urlsafe_b64encode as b64e

from flask import Blueprint, make_response, redirect, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_PERFIL", "BitBastion{flag_de_prueba_local}")
CLAVE = hashlib.sha256(b"perfil:" + FLAG.encode()).digest()
bp = Blueprint("perfil", __name__, url_prefix="/perfil")


def _b(d):
    return b64e(d).decode().rstrip("=")


def _db(s):
    return b64d(s + "=" * (-len(s) % 4))


def firmar(perfil):
    cuerpo = json.dumps(perfil, separators=(",", ":"), sort_keys=True).encode()
    firma = hmac.new(CLAVE, cuerpo, hashlib.sha256).digest()
    return f"{_b(cuerpo)}.{_b(firma)}"


def leer(token):
    try:
        cuerpo, firma = token.split(".")
        datos = _db(cuerpo)
        if not hmac.compare_digest(_db(firma), hmac.new(CLAVE, datos, hashlib.sha256).digest()):
            return None
        d = json.loads(datos)
        return d if isinstance(d, dict) else None
    except Exception:
        return None


FORM = """<form method="post" action="/perfil/guardar">
  <label>Nombre<input name="nombre" placeholder="tu nombre"></label>
  <label>Lema<input name="lema" placeholder="tu lema"></label>
  <label>Color favorito<input name="color" placeholder="verde"></label>
  <button class="btn primary">Guardar perfil</button>
</form>"""


@bp.route("/")
def index():
    perfil = leer(request.cookies.get("perfil", "")) or {}
    if perfil.get("rol") == "directiva":
        cuerpo = ventana("directiva",
                         "<p>Panel reservado a la <b>directiva</b> del club.</p>"
                         f"<span class='flag'>{escape(FLAG)}</span>")
        return pagina("Perfil · directiva", cuerpo, "perfil")
    ficha = ""
    if perfil:
        ficha = ventana("ficha", "".join(
            f"<p><b>{escape(k)}:</b> {escape(str(v))}</p>" for k, v in perfil.items()))
    intro = ("Crea tu ficha de socio. El panel de la directiva solo lo ve quien tiene "
             "rol 'directiva'... y a ti el sistema te asigna 'socio'.")
    return pagina("Tu perfil", ficha + ventana("perfil", FORM), "perfil", intro)


@bp.route("/guardar", methods=["POST"])
def guardar():
    perfil = {k: v[:80] for k, v in request.form.items()}   # BUG: acepta TODOS los campos del formulario
    perfil.setdefault("rol", "socio")                       # debería FORZAR rol='socio', no usar setdefault
    resp = make_response(redirect("/perfil/"))
    resp.set_cookie("perfil", firmar(perfil), path="/perfil", httponly=True, samesite="Lax")
    return resp
