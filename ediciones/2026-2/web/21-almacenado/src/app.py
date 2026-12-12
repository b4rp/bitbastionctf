"""Servicio independiente del reto (antes compartía el proceso de arena; separado para que
cada reto tenga su propio contenedor). Mismo hardening y marco visual que el resto."""
import hashlib

from flask import Flask, redirect

import almacenado
from hardening import proteger
from marco import registrar

CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src * data:; frame-ancestors 'none'; base-uri 'none'"

app = Flask(__name__)
proteger(app, max_body=200_000, rps=50, rafaga=500, csp=CSP)
registrar(app, "almacenado")
app.secret_key = hashlib.sha256(almacenado.FLAG.encode()).hexdigest()
app.register_blueprint(almacenado.bp)


@app.route("/")
def inicio():
    return redirect(almacenado.bp.url_prefix + "/")
