"""Reto: JWT que acepta alg "none". Firmado y verificado a mano para que el fallo sea visible."""
import base64
import hashlib
import hmac
import json
import os

from flask import Blueprint, make_response, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_PASE", "BitBastion{flag_de_prueba_local}")
CLAVE = hashlib.sha256(b"pase:" + FLAG.encode()).digest()
bp = Blueprint("pase", __name__, url_prefix="/pase")


def b64(datos):
    return base64.urlsafe_b64encode(datos).decode().rstrip("=")


def des_b64(texto):
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def firmar(mensaje):
    return b64(hmac.new(CLAVE, mensaje.encode(), hashlib.sha256).digest())


def crear(datos):
    mensaje = ".".join(b64(json.dumps(p, separators=(",", ":")).encode())
                       for p in ({"alg": "HS256", "typ": "JWT"}, datos))
    return f"{mensaje}.{firmar(mensaje)}"


def leer(token):
    """Datos del pase, o None si no es válido."""
    try:
        cabecera, cuerpo, firma = token.split(".")
        alg = str(json.loads(des_b64(cabecera))["alg"])
        # BUG: si el propio pase dice que no va firmado, se le cree
        if alg.lower() != "none" and not (alg == "HS256" and hmac.compare_digest(
                firma.encode(), firmar(f"{cabecera}.{cuerpo}").encode())):
            return None
        datos = json.loads(des_b64(cuerpo))
        return datos if isinstance(datos, dict) else None
    except Exception:
        return None


@bp.route("/")
def index():
    token = request.cookies.get("pase")
    nuevo = token is None
    if nuevo:
        token = crear({"socio": "visitante", "rol": "visitante"})
    datos = leer(token)
    if datos is None:
        contenido, estado = "<div class='alert err'>Pase no válido. Borra la cookie <code>pase</code> y vuelve a entrar.</div>", 400
    else:
        estado = 200
        contenido = (f"<p>Socio: <b>{escape(str(datos.get('socio', '?')))}</b><br>"
                     f"Rol: <b>{escape(str(datos.get('rol', '?')))}</b></p>")
        if datos.get("rol") == "directiva":
            contenido += f"<p>Acceso a la sala de la directiva:<br><span class='flag'>{escape(FLAG)}</span></p>"
        else:
            contenido += "<div class='alert err'>La sala solo se abre para el rol <code>directiva</code>.</div>"
        contenido += f"<p class='mut'>Tu pase digital (JWT):</p><pre>{escape(token)}</pre>"
    resp = make_response(pagina("Pase digital", ventana("pase", contenido), "pase",
                                "Cada socio entra a las salas con un pase firmado."), estado)
    if nuevo:
        resp.set_cookie("pase", token, path="/pase", samesite="Lax")
    return resp
