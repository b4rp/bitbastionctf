"""Servicio independiente del reto (antes compartía el proceso de laboratorio; separado para que
cada reto tenga su propio contenedor). Mismo hardening y marco visual que el resto."""
import hashlib

from flask import Flask, redirect

import fugagit
from hardening import proteger
from marco import registrar

app = Flask(__name__)
proteger(app, rps=50, rafaga=500)
registrar(app, "git")
app.secret_key = hashlib.sha256(fugagit.FLAG.encode()).hexdigest()
app.register_blueprint(fugagit.bp)


@app.route("/")
def inicio():
    return redirect(fugagit.bp.url_prefix + "/")
