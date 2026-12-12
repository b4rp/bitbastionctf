import hashlib, os, secrets, sqlite3, time
from flask import Flask, flash, get_flashed_messages, redirect, request, session
from markupsafe import escape

app = Flask(__name__)
from hardening import proteger
from marco import pagina, registrar, ventana
proteger(app)
registrar(app, "login")
FLAG = os.environ.get("FLAG", "BitBastion{flag_de_prueba_local}")
# Clave de sesión estable entre workers y reinicios (derivada de la flag, que es secreta)
app.secret_key = hashlib.sha256(b"login-sesion:" + FLAG.encode()).hexdigest()
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
ADMIN_PASS = secrets.token_hex(32)

FORM = ventana("acceso", """<form method="post">
  <label>usuario<input name="usuario" placeholder="usuario" autocomplete="off"></label>
  <label>contraseña<input name="password" type="password" placeholder="contraseña"></label>
  <button class="btn primary block">Entrar</button>
  <p><small>¿Solo quieres mirar? Entra como <code>invitado</code> / <code>invitado</code>.</small></p>
</form>""") + """
<!-- TODO(dev): quitar el modo debug antes de producción -> /?debug=1 -->"""


def portal(cuerpo):
    avisos = "".join(f"<div class='alert ok'>{escape(m)}</div>" for m in get_flashed_messages())
    return pagina("Portal de miembros", avisos + cuerpo, "login")


# La inyección SQL es el objetivo del reto, pero solo debe poder LEER la tabla de usuarios.
# El autorizador de SQLite bloquea todo lo demás (ATTACH, PRAGMA, escrituras, DDL, load_extension,
# randomblob/zeroblob...) y el manejador de progreso corta consultas que tarden demasiado.
FUNCIONES_OK = {"abs", "avg", "char", "coalesce", "count", "glob", "group_concat", "hex", "ifnull", "iif",
                "instr", "length", "like", "lower", "ltrim", "max", "min", "nullif", "printf", "quote",
                "replace", "round", "rtrim", "substr", "substring", "sum", "total", "trim", "typeof",
                "unicode", "upper", "sqlite_version", "random", "likely", "unlikely"}
ACCIONES_OK = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_RECURSIVE}


def autorizar(accion, a1, a2, bd, origen):
    if accion in ACCIONES_OK:
        return sqlite3.SQLITE_OK
    if accion == sqlite3.SQLITE_FUNCTION and (a2 or "").lower() in FUNCIONES_OK:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def db():
    con = sqlite3.connect(":memory:")  # base nueva en cada petición: nadie puede romperla
    con.execute("CREATE TABLE usuarios (id INTEGER PRIMARY KEY, usuario TEXT, password TEXT)")
    con.executemany("INSERT INTO usuarios (usuario, password) VALUES (?, ?)",
                    [("admin", ADMIN_PASS), ("invitado", "invitado"), ("sirbastian", secrets.token_hex(16))])
    for limite, valor in (("SQLITE_LIMIT_LENGTH", 20_000), ("SQLITE_LIMIT_SQL_LENGTH", 3_000),
                          ("SQLITE_LIMIT_EXPR_DEPTH", 30), ("SQLITE_LIMIT_COMPOUND_SELECT", 10)):
        if hasattr(sqlite3, limite):               # setlimit existe desde Python 3.11
            con.setlimit(getattr(sqlite3, limite), valor)
    con.set_authorizer(autorizar)
    limite = time.monotonic() + 0.3
    con.set_progress_handler(lambda: 1 if time.monotonic() > limite else 0, 1000)
    return con


@app.route("/", methods=["GET", "POST"])
def login():
    if "usuario" in session:
        return redirect("/panel")
    debug = request.values.get("debug") == "1"
    if request.method == "GET":
        return portal(FORM)
    u, p = request.form.get("usuario", "")[:200], request.form.get("password", "")[:200]
    consulta = f"SELECT usuario FROM usuarios WHERE usuario = '{u}' AND password = '{p}'"
    extra = ventana("debug", f"<b>DEBUG:</b> <code>{escape(consulta)}</code>") if debug else ""
    try:
        fila = db().execute(consulta).fetchone()
    except sqlite3.Error as e:
        return portal(f"<div class='alert err'>Error en la base de datos: {escape(str(e))}</div>{extra}{FORM}")
    if not fila:
        return portal(f"<div class='alert err'>Usuario o contraseña incorrectos.</div>{extra}{FORM}")
    session["usuario"] = fila[0]
    return redirect("/panel")


@app.route("/panel")
def panel():
    usuario = session.get("usuario")
    if not usuario:
        return redirect("/")
    barra = (f"<div class='panel fila'><span>Sesión iniciada como <b>{escape(usuario)}</b></span>"
             "<form method='post' action='/logout'><button class='btn sm'>Cerrar sesión</button></form></div>")
    if usuario == "admin":
        contenido = f"<p>Bienvenido, <b>admin</b>.</p><p>La flag es:<br><span class='flag'>{escape(FLAG)}</span></p>"
    else:
        contenido = (f"<p>Bienvenido, <b>{escape(usuario)}</b>.</p>"
                     "<p>No hay nada interesante para ti aquí. Solo admin ve la flag.</p>")
    return portal(barra + ventana("panel", contenido))


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.")
    return redirect("/")
