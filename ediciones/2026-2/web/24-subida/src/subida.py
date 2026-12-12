"""Reto: subida de archivos. Solo deberían subirse imágenes, pero la validación mira solo la
ÚLTIMA extensión. Con una doble extensión (p. ej. shell.php.png) el archivo pasa el filtro, y
al abrirlo un intérprete PHP FICTICIO lo 'ejecuta'. Nada real se ejecuta: hay una shell simulada."""
import os
import re

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_SUBIDA", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("subida", __name__, url_prefix="/subida")
IMAGENES = (".jpg", ".jpeg", ".png", ".gif", ".webp")
ARCHIVOS = {}
FS = {"flag.txt": FLAG, "/flag.txt": FLAG, "/var/www/flag.txt": FLAG}


def _pagina(titulo, cuerpo, reto, intro=""):
    return pagina(titulo, cuerpo, reto, intro)


def shell_falsa(cmd):
    cmd = (cmd or "").strip()
    if cmd in ("ls", "ls -la", "dir"):
        return "flag.txt  index.php  subidas/"
    if cmd == "id":
        return "uid=33(www-data) gid=33(www-data) groups=33(www-data)"
    if cmd == "whoami":
        return "www-data"
    if cmd.startswith("cat "):
        obj = cmd[4:].strip()
        return FS.get(obj) or FS.get("/" + obj) or f"cat: {obj}: No existe el archivo"
    return f"sh: {cmd}: orden no encontrada"


def correr_php(codigo, params):
    m = re.search(r"(?:system|passthru|shell_exec|exec)\s*\(\s*\$_GET\[['\"](\w+)['\"]\]\s*\)", codigo)
    if m:
        return shell_falsa(params.get(m.group(1), ""))
    m = re.search(r"(?:system|passthru|shell_exec|exec)\s*\(\s*['\"]([^'\"]+)['\"]\s*\)", codigo)
    if m:
        return shell_falsa(m.group(1))
    m = re.search(r"echo\s+['\"]([^'\"]*)['\"]", codigo)
    return m.group(1) if m else "(sin salida)"


@bp.route("/", methods=["GET", "POST"])
def index():
    aviso = ""
    if request.method == "POST":
        f = request.files.get("archivo")
        nombre = os.path.basename(f.filename) if f and f.filename else ""
        if not nombre:
            aviso = "<div class='alert err'>No elegiste ningún archivo.</div>"
        elif not nombre.lower().endswith(IMAGENES):
            aviso = "<div class='alert err'>Solo se permiten imágenes (.jpg, .png, .gif...).</div>"
        else:
            ARCHIVOS[nombre] = f.read().decode("utf-8", "replace")[:4000]
            aviso = (f"<div class='alert ok'>Subido: <a href='/subida/archivos/{escape(nombre)}'>"
                     f"{escape(nombre)}</a></div>")
    lista = "".join(f"<li><a href='/subida/archivos/{escape(n)}'>{escape(n)}</a></li>" for n in ARCHIVOS) \
        or "<li class='mut'>aún no hay archivos</li>"
    cuerpo = ventana("subir foto", f"""{aviso}
      <form method="post" action="/subida/" enctype="multipart/form-data">
        <label>Foto de perfil<input type="file" name="archivo"></label>
        <button class="btn primary">Subir</button>
      </form>
      <h3>Archivos subidos</h3><ul>{lista}</ul>""")
    intro = "Sube tu foto de perfil. Solo se aceptan imágenes... ¿seguro que el filtro es suficiente?"
    return _pagina("Foto de perfil", cuerpo, "subida", intro)


@bp.route("/archivos/<path:nombre>")
def archivo(nombre):
    nombre = os.path.basename(nombre)
    if nombre not in ARCHIVOS:
        return _pagina("No encontrado", ventana("archivo", "<div class='alert err'>No existe.</div>"),
                       "subida"), 404
    contenido = ARCHIVOS[nombre]
    if ".ph" in nombre.lower():                       # .php, .phtml, .php5... -> intérprete ficticio
        salida = correr_php(contenido, request.args)
        cuerpo = ventana("salida", f"<div class='alert ok'>El servidor interpretó "
                         f"<b>{escape(nombre)}</b> como PHP. Salida:</div>"
                         f"<div class='tarjeta'><pre>{escape(salida)}</pre></div>")
        return _pagina("Ejecución", cuerpo, "subida")
    cuerpo = ventana("archivo", f"<p>Vista previa de <b>{escape(nombre)}</b>:</p>"
                     f"<div class='tarjeta'><pre>{escape(contenido)}</pre></div>")
    return _pagina("Archivo", cuerpo, "subida")
