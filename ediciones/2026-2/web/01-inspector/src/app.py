import os
from flask import Flask, Response

app = Flask(__name__)
from hardening import proteger
from marco import TEMA, pagina, registrar, ventana
proteger(app)
registrar(app, "inspector")
FLAG = os.environ.get("FLAG", "BitBastion{flag_de_prueba_local}")
n = len(FLAG) // 3
P1, P2, P3 = FLAG[:n], FLAG[n:2 * n], FLAG[2 * n:]


@app.route("/")
def index():
    cuerpo = ventana("inspector", "<h2>¿Dónde está la flag?</h2>"
                     "<p>Un buen hacker nunca se queda con lo que ve en pantalla. Inspecciona todo.</p>")
    cuerpo += f"\n<!-- Nota del desarrollador: parte 1 de 3 de la flag: {P1} -->\n"
    cuerpo += "<footer>Hecho con ❤ por la directiva de BitBastion</footer>"
    # Este reto usa sus propios style.css y app.js: ahí están las partes 2 y 3.
    return pagina("Inspector", cuerpo, "inspector", "Bienvenido al sitio oficial del club de ciberseguridad.",
                  css="/static/style.css", js="/static/app.js")


@app.route("/static/style.css")
def css():
    tema = (TEMA / "estilo.css").read_text(encoding="utf-8").replace("url(", "url(/_tema/")
    return Response(f"/* Estilos del sitio.  Parte 2 de 3: {P2} */\n{tema}", mimetype="text/css")


@app.route("/static/app.js")
def js():
    tema = (TEMA / "tema.js").read_text(encoding="utf-8")
    return Response(f"""// Script principal del sitio
console.log("Bienvenido a BitBastion. ¿Buscas algo?");
// Parte 3 de 3: {P3}
{tema}""", mimetype="application/javascript")
