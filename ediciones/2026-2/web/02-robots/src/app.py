import os
from flask import Flask, Response, abort

app = Flask(__name__)
from hardening import proteger
from marco import pagina, registrar, ventana
proteger(app)
registrar(app, "robots")
FLAG = os.environ.get("FLAG", "BitBastion{flag_de_prueba_local}")
ZONA = "/zona-secreta-de-la-directiva"

@app.route("/")
def index():
    cuerpo = ventana("robots", "<h2>Sitio en construcción</h2><p>Por ahora solo los robots buscadores pasan por aquí... "
                     "y les dijimos muy claramente a dónde <b>no</b> deben ir.</p>")
    return pagina("Robots", cuerpo, "robots")

@app.route("/robots.txt")
def robots():
    return Response(f"User-agent: *\nDisallow: /cgi-bin/\nDisallow: {ZONA}/\nDisallow: /tmp/\n",
                    mimetype="text/plain")

@app.route(ZONA + "/")
def zona():
    cuerpo = ventana("zona", "<h2>Índice de archivos</h2><ul class='archivos'>"
                     f"<li><a href='{ZONA}/actas.txt'>actas.txt</a></li>"
                     f"<li><a href='{ZONA}/flag.txt'>flag.txt</a></li></ul>")
    return pagina("Zona secreta", cuerpo, "robots", "Solo para la directiva.")

@app.route(ZONA + "/actas.txt")
def actas():
    return Response("Acta 1: decidimos esconder la flag usando robots.txt. Idea brillante.\n",
                    mimetype="text/plain")

@app.route(ZONA + "/flag.txt")
def flag():
    return Response(FLAG + "\n", mimetype="text/plain")
