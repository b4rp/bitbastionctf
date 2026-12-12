"""Reto: deserialización insegura. Las preferencias del usuario viajan en la cookie
'prefs' = base64(JSON). Al cargarlas, si el objeto trae una directiva __reduce__ el servidor
'reconstruye' el objeto llamando a la función indicada (como hace pickle). TODO SIMULADO: las
funciones viven en un registro falso y los comandos los atiende una shell FICTICIA."""
import base64
import json
import os

from flask import Blueprint, make_response, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_SERIAL", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("serial", __name__, url_prefix="/serial")
FS = {"flag.txt": FLAG, "/flag.txt": FLAG, "/home/club/flag.txt": FLAG}


def _pagina(titulo, cuerpo, reto, intro=""):
    return pagina(titulo, cuerpo, reto, intro)


def shell_falsa(cmd):
    cmd = (cmd or "").strip()
    if cmd in ("ls", "ls -la", "dir"):
        return "config.env  flag.txt  index.html"
    if cmd == "id":
        return "uid=1000(club) gid=1000(club) groups=1000(club)"
    if cmd == "whoami":
        return "club"
    if cmd.startswith("cat "):
        obj = cmd[4:].strip()
        return FS.get(obj) or FS.get("/" + obj) or f"cat: {obj}: No existe el archivo"
    return f"sh: {cmd}: orden no encontrada"


REGISTRO = {"os.system": shell_falsa, "subprocess.check_output": shell_falsa,
            "subprocess.getoutput": shell_falsa, "os.popen": shell_falsa}


def _b64d(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def deserializar(obj):
    if isinstance(obj, dict) and "__reduce__" in obj:
        func, arg = obj["__reduce__"]
        if func in REGISTRO:
            return {"_salida": REGISTRO[func](arg if isinstance(arg, str) else " ".join(map(str, arg)))}
        return {"_salida": f"[función no permitida: {func}]"}
    return obj if isinstance(obj, dict) else {}


@bp.route("/guardar")
def guardar():
    prefs = {"tema": request.args.get("tema", "oscuro"), "color": request.args.get("color", "verde")}
    tok = base64.urlsafe_b64encode(json.dumps(prefs).encode()).decode().rstrip("=")
    resp = make_response(_pagina("Preferencias guardadas",
                                 ventana("prefs", "<div class='alert ok'>Preferencias guardadas en tu "
                                         "cookie <code>prefs</code>.</div><p><a href='/serial/'>← Volver</a></p>"),
                                 "serial"))
    resp.set_cookie("prefs", tok, samesite="Lax")
    return resp


@bp.route("/")
def index():
    tok = request.cookies.get("prefs")
    datos, salida, crudo = {}, None, None
    if tok:
        try:
            crudo = _b64d(tok).decode()
            datos = deserializar(json.loads(crudo))
            if isinstance(datos, dict):
                salida = datos.pop("_salida", None)
        except Exception:
            datos = {}
    vista = escape(json.dumps(datos, ensure_ascii=False)) if datos else "(sin preferencias)"
    extra = (f"<div class='alert ok'>Salida de la reconstrucción:</div>"
             f"<span class='flag'>{escape(str(salida))}</span>") if salida else ""
    cuerpo = ventana("preferencias", f"""<p>Tus preferencias actuales (deserializadas de la cookie
      <code>prefs</code>):</p><div class="tarjeta"><pre>{vista}</pre></div>{extra}
      <p class="mut">Cambia tu tema: <a href="/serial/guardar?tema=claro">claro</a> ·
      <a href="/serial/guardar?tema=oscuro">oscuro</a>. La cookie es
      <code>base64(JSON)</code>; el servidor la deserializa al estilo de <code>pickle</code>.</p>""")
    intro = ("El servidor recuerda tus preferencias deserializando la cookie <code>prefs</code>. "
             "¿Qué pasa si el objeto serializado pide 'reconstruirse' llamando a una función?")
    return _pagina("Tus preferencias", cuerpo, "serial", intro)
