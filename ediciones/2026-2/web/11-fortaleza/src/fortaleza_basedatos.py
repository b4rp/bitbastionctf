"""Muralla 2: el tablón de anuncios. Autorizador de solo lectura (igual que web/04-login),
más un filtro de palabras que obliga a usar comentarios en línea para esquivarlo."""
import hashlib
import re
import sqlite3
import time

CLAVE_CENTINELA = "trustno1"   # contraseña débil, pensada para romperse con un diccionario
FUNCIONES_OK = {"abs", "char", "coalesce", "group_concat", "hex", "ifnull", "instr", "length",
                "like", "lower", "ltrim", "printf", "quote", "replace", "rtrim", "substr",
                "substring", "trim", "typeof", "unicode", "upper"}
ACCIONES_OK = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_RECURSIVE}
FILTRO = re.compile(r"union\s+select|drop\s+table|;", re.I)   # bloquea la forma "de libro"


def autorizar(accion, a1, a2, bd, origen):
    if accion in ACCIONES_OK:
        return sqlite3.SQLITE_OK
    if accion == sqlite3.SQLITE_FUNCTION and (a2 or "").lower() in FUNCIONES_OK:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def conexion():
    con = sqlite3.connect(":memory:")   # base nueva en cada petición: nadie puede romperla
    con.executescript("""
    CREATE TABLE anuncios(id INTEGER PRIMARY KEY, titulo TEXT, cuerpo TEXT);
    CREATE TABLE miembros(id INTEGER PRIMARY KEY, usuario TEXT, clave_md5 TEXT, rango TEXT);
    """)
    con.executemany("INSERT INTO anuncios (titulo, cuerpo) VALUES (?, ?)", [
        ("Reunión del jueves", "Laboratorio 3, 17:00. Traer el portátil."),
        ("Mantenimiento", "El tablón se reescribió esta semana; algunas consultas viejas ya no sirven."),
        ("Ronda de guardia", "centinela cubre la puerta norte. Su contraseña sigue siendo la de siempre."),
    ])
    con.executemany("INSERT INTO miembros (usuario, clave_md5, rango) VALUES (?, ?, ?)", [
        ("centinela", hashlib.md5(CLAVE_CENTINELA.encode()).hexdigest(), "centinela"),
        ("capitan_real", hashlib.md5("no_se_usa_esta_cuenta".encode()).hexdigest(), "capitan"),
    ])
    for limite, valor in (("SQLITE_LIMIT_SQL_LENGTH", 500), ("SQLITE_LIMIT_EXPR_DEPTH", 20),
                          ("SQLITE_LIMIT_COMPOUND_SELECT", 4)):
        if hasattr(sqlite3, limite):
            con.setlimit(getattr(sqlite3, limite), valor)
    con.set_authorizer(autorizar)
    limite = time.monotonic() + 0.3
    con.set_progress_handler(lambda: 1 if time.monotonic() > limite else 0, 1000)
    return con


def buscar(q):
    """Devuelve (filas, bloqueada). `filas` son tuplas (col1, col2); `bloqueada` si el filtro saltó."""
    q = q[:300]
    if FILTRO.search(q):
        return [], True
    consulta = f"SELECT titulo, cuerpo FROM anuncios WHERE titulo LIKE '%{q}%' OR cuerpo LIKE '%{q}%'"
    try:
        return conexion().execute(consulta).fetchall(), False
    except sqlite3.Error as e:
        return [("Error", str(e))], False


def comprobar_acceso(usuario, clave):
    fila = conexion().execute("SELECT rango FROM miembros WHERE usuario = ? AND clave_md5 = ?",
                              (usuario, hashlib.md5(clave.encode()).hexdigest())).fetchone()
    return fila[0] if fila else None
