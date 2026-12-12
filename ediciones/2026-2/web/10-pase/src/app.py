"""Servicio independiente del reto (antes compartía el proceso de laboratorio; separado para que
cada reto tenga su propio contenedor). Mismo hardening y marco visual que el resto."""
import hashlib

from flask import Flask, redirect

import pase
from hardening import proteger
from marco import registrar

app = Flask(__name__)
proteger(app, rps=50, rafaga=500)
registrar(app, "pase")
app.secret_key = hashlib.sha256(pase.FLAG.encode()).hexdigest()
app.register_blueprint(pase.bp)


@app.route("/")
def inicio():
    return redirect(pase.bp.url_prefix + "/")
