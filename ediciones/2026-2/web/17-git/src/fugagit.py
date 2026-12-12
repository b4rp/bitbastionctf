"""Reto: fuga del directorio .git. El sitio se desplegó con su carpeta .git accesible.
Volcando .git y recorriendo los objetos se reconstruye un archivo de configuración con
credenciales que NO está servido en la web. Los objetos git (blob/tree/commit) se generan
en Python puro a partir de la FLAG: no hace falta el binario git y la flag es inyectable."""
import hashlib
import os
import zlib

from flask import Blueprint, Response, abort
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_GIT", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("fugagit", __name__, url_prefix="/git")


def _pagina(titulo, cuerpo, reto, intro=""):
    return pagina(titulo, cuerpo, reto, intro)


def _obj(tipo, cuerpo):
    crudo = f"{tipo} {len(cuerpo)}".encode() + b"\x00" + cuerpo
    return hashlib.sha1(crudo).hexdigest(), zlib.compress(crudo)


# blob con el "secreto" que se coló en el repositorio
SECRETO = (f"# despliegue del Club BitBastion — NO versionar\n"
           f"DB_HOST=127.0.0.1\nDB_PASS=club2026\n"
           f"ADMIN_TOKEN={FLAG}\n").encode()
BLOB_SHA, BLOB_Z = _obj("blob", SECRETO)
IDX_SHA, IDX_Z = _obj("blob", b"<h1>Club BitBastion</h1>\n")


def _tree(entradas):
    cuerpo = b""
    for modo, nombre, sha in sorted(entradas, key=lambda e: e[1]):
        cuerpo += f"{modo} {nombre}".encode() + b"\x00" + bytes.fromhex(sha)
    return _obj("tree", cuerpo)


TREE_SHA, TREE_Z = _tree([("100644", "index.html", IDX_SHA), ("100644", "config.env", BLOB_SHA)])
_FIRMA = "deploy <deploy@bitbastion.club> 1765000000 +0000"
COMMIT = (f"tree {TREE_SHA}\nauthor {_FIRMA}\ncommitter {_FIRMA}\n\n"
          f"deploy inicial del sitio del club\n").encode()
COMMIT_SHA, COMMIT_Z = _obj("commit", COMMIT)

OBJETOS = {BLOB_SHA: BLOB_Z, IDX_SHA: IDX_Z, TREE_SHA: TREE_Z, COMMIT_SHA: COMMIT_Z}
ARCHIVOS = {
    "HEAD": b"ref: refs/heads/main\n",
    "refs/heads/main": (COMMIT_SHA + "\n").encode(),
    "ORIG_HEAD": (COMMIT_SHA + "\n").encode(),
    "config": (b"[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = false\n"
               b'[remote "origin"]\n\turl = https://github.com/bitbastion/sitio-club.git\n'),
    "description": b"Unnamed repository; edit this file 'description' to name the repository.\n",
    "logs/HEAD": (f"{'0' * 40} {COMMIT_SHA} {_FIRMA}\tcommit (initial): deploy inicial del sitio del club\n").encode(),
    "objects/info/packs": b"",
}


@bp.route("/")
def index():
    intro = "Un sitio recién desplegado del club. ¿Habrán quedado archivos de más en el servidor?"
    cuerpo = ventana("sitio", "<h1>Club BitBastion</h1><p>Sitio web en construcción. ¡Vuelve pronto!</p>"
                              "<!-- desplegado con git push, estilo rápido -->")
    return _pagina("Club BitBastion", cuerpo, "git", intro)


@bp.route("/.git/<path:ruta>")
def git(ruta):
    ruta = ruta.strip("/")
    if ruta in ARCHIVOS:
        return Response(ARCHIVOS[ruta], mimetype="text/plain")
    if ruta.startswith("objects/"):
        sha = ruta[len("objects/"):].replace("/", "")
        if sha in OBJETOS:
            return Response(OBJETOS[sha], mimetype="application/octet-stream")
    abort(404)
