import os, random
from flask import Flask, abort
from markupsafe import escape

app = Flask(__name__)
from hardening import proteger
from marco import pagina, registrar, ventana
proteger(app)
registrar(app, "notas")
FLAG = os.environ.get("FLAG", "BitBastion{flag_de_prueba_local}")
AUTORES = ["lucia", "mateo", "valentina", "diego", "sofia", "tomas", "camila", "nicolas"]
TEXTOS = ["Comprar café para la reunión del jueves.", "Practicar buffer overflows este finde.",
          "Recordar renovar el dominio del club.", "Ideas para el próximo CTF: más crypto.",
          "Lista de charlas: OSINT, Wireshark, Burp.", "Contraseña del wifi del aula: (pídela en persona)",
          "No olvidar llevar el Raspberry Pi.", "Leer el writeup del reto de reversing."]
rnd = random.Random(31337)
NOTAS = {}
for i in range(1, 60):
    if rnd.random() < 0.7:
        NOTAS[i] = (rnd.choice(AUTORES), f"Nota #{i}", rnd.choice(TEXTOS))
NOTAS[23] = ("sirbastian", "Credenciales del servidor", f"Para no olvidarla: {FLAG}")
NOTAS[57] = ("recluta", "Mi primera nota", "¡Me uní a BitBastion! Hoy empiezo a aprender.")
NOTAS[58] = ("recluta", "Pendientes", "Resolver todos los retos del CTF.")
NOTAS[59] = ("recluta", "Duda", "¿Por qué las URLs de mis notas tienen números tan bajos?")

def notas(cuerpo):
    return pagina("BitNotas", cuerpo, "notas", "Sesión iniciada como recluta.")


@app.route("/")
def index():
    mias = "".join(f"<li><a href='/nota/{i}'>{escape(n[1])}</a></li>"
                   for i, n in NOTAS.items() if n[0] == "recluta")
    return notas(ventana("mis-notas", f"<h2>Mis notas</h2><ul class='archivos'>{mias}</ul>"))


@app.route("/nota/<int:nid>")
def nota(nid):
    if nid not in NOTAS:
        abort(404)
    autor, titulo, texto = NOTAS[nid]
    # BUG: nunca se comprueba que autor == usuario de la sesión
    return notas(ventana(f"nota/{nid}", f"<h2>{escape(titulo)}</h2><p>{escape(texto)}</p>"
                         f"<p class='mut'>Autor: {escape(autor)}</p><a href='/'>← Volver</a>"))
