"""Servicio independiente del reto (antes compartía el proceso de laboratorio; separado para que
cada reto tenga su propio contenedor). Mismo hardening y marco visual que el resto."""
import hashlib

from flask import Flask, redirect

import redireccion
from hardening import proteger
from marco import registrar

app = Flask(__name__)
proteger(app, rps=50, rafaga=500)
registrar(app, "redireccion")
app.secret_key = hashlib.sha256(redireccion.FLAG.encode()).hexdigest()
app.register_blueprint(redireccion.bp)


@app.route("/")
def inicio():
    return redirect(redireccion.bp.url_prefix + "/")
