"""Reto: SQLi a ciegas (boolean-based). El buscador de socios solo responde SÍ/NO, pero la
condición es inyectable; con un oráculo booleano se extrae la flag carácter a carácter.
Base nueva en memoria por petición + autorizador de SQLite (solo lectura) = seguro."""
import os
import sqlite3
import time

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_CIEGA", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("ciega", __name__, url_prefix="/ciega")

FUNCIONES_OK = {"abs", "coalesce", "glob", "hex", "ifnull", "iif", "instr", "length", "like", "lower",
                "ltrim", "nullif", "printf", "quote", "replace", "rtrim", "substr", "substring",
                "trim", "typeof", "unicode", "upper", "sqlite_version", "likely", "unlikely"}
ACCIONES_OK = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_RECURSIVE}


def autorizar(accion, a1, a2, bd, origen):
    if accion in ACCIONES_OK:
        return sqlite3.SQLITE_OK
    if accion == sqlite3.SQLITE_FUNCTION and (a2 or "").lower() in FUNCIONES_OK:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def db():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE miembros (usuario TEXT)")
    con.executemany("INSERT INTO miembros (usuario) VALUES (?)",
                    [("admin",), ("recluta",), ("centinela",), ("invitado",)])
    con.execute("CREATE TABLE secretos (valor TEXT)")
    con.execute("INSERT INTO secretos (valor) VALUES (?)", (FLAG,))
    for limite, valor in (("SQLITE_LIMIT_LENGTH", 20_000), ("SQLITE_LIMIT_SQL_LENGTH", 3_000),
                          ("SQLITE_LIMIT_EXPR_DEPTH", 40), ("SQLITE_LIMIT_COMPOUND_SELECT", 10)):
        if hasattr(sqlite3, limite):
            con.setlimit(getattr(sqlite3, limite), valor)
    con.set_authorizer(autorizar)
    corte = time.monotonic() + 0.3
    con.set_progress_handler(lambda: 1 if time.monotonic() > corte else 0, 1000)
    return con


FORM = ventana("buscar", """<form method="get" action="/ciega/">
  <label>¿Es socio del club?<input name="u" placeholder="nombre de socio" autocomplete="off"></label>
  <button class="btn primary">Comprobar</button>
</form>""")


@bp.route("/")
def index():
    u = request.args.get("u")
    aviso = ""
    if u is not None:
        consulta = f"SELECT 1 FROM miembros WHERE usuario = '{u}' LIMIT 1"
        try:
            existe = db().execute(consulta).fetchone() is not None
        except sqlite3.Error:
            existe = False      # a ciegas: no se filtra el error, solo SÍ/NO
        aviso = (f"<div class='alert ok'>Afirmativo: <b>{escape(u)}</b> pertenece al club.</div>" if existe
                 else "<div class='alert err'>Negativo: ese nombre no está en el club.</div>")
    intro = ("Comprueba si un nombre pertenece a un miembro. La herramienta solo responde "
             "afirmativo o negativo: nunca muestra datos ni errores.")
    return pagina("¿Eres socio?", aviso + FORM, "ciega", intro)
