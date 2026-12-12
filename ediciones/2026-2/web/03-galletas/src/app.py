import base64, json, os
from flask import Flask, make_response, request
from markupsafe import escape

app = Flask(__name__)
from hardening import proteger
from marco import pagina, registrar, ventana
proteger(app)
registrar(app, "galletas")
FLAG = os.environ.get("FLAG", "BitBastion{flag_de_prueba_local}")
def codificar(d):
    return base64.b64encode(json.dumps(d).encode()).decode()

def panel(contenido):
    cuerpo = ventana("panel", contenido) + "<footer>Sesiones gestionadas con galletas caseras.</footer>"
    return pagina("Panel del club", cuerpo, "galletas")


@app.route("/")
def index():
    cookie = request.cookies.get("sesion")
    if not cookie:
        resp = make_response(panel("<p>Bienvenido, nuevo visitante. Recarga la página para ver tu panel.</p>"))
        resp.set_cookie("sesion", codificar({"usuario": "invitado", "admin": False}))
        return resp
    try:
        datos = json.loads(base64.b64decode(cookie))
        usuario, admin = str(datos.get("usuario", "?")), datos.get("admin")
    except Exception:
        return panel("<div class='alert err'>Galleta corrupta. Borra tus cookies y vuelve a entrar.</div>"), 400
    if admin is True or str(admin).lower() == "true":
        return panel(f"<p>Hola, administrador <b>{escape(usuario)}</b>.</p>"
                     f"<p>Aquí tienes la flag:<br><span class='flag'>{escape(FLAG)}</span></p>")
    return panel(f"<p>Hola, <b>{escape(usuario)}</b>.</p>"
                 "<div class='alert err'>Solo los administradores pueden ver la flag.</div>")
