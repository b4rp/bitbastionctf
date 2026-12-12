"""Endurecimiento común de los retos web: tamaño de cuerpo, anti-flood y cabeceras.

Fuente única: web/_comun/hardening.py (se copia a cada reto con ../sincronizar.py).
"""
import threading
import time
from collections import defaultdict

from flask import request


def proteger(app, max_body=4096, rps=20, rafaga=100, csp=None):
    app.config["MAX_CONTENT_LENGTH"] = max_body
    cubos, lock = defaultdict(lambda: [float(rafaga), time.monotonic()]), threading.Lock()
    cabecera_csp = csp or ("default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; "
                           "base-uri 'none'; form-action 'self'")

    @app.before_request
    def _limite():
        # El servidor solo escucha en localhost: la única fuente de esta cabecera es el túnel.
        ip = request.headers.get("CF-Connecting-IP") or request.remote_addr or "?"
        ahora = time.monotonic()
        with lock:
            c = cubos[ip]
            c[0] = min(rafaga, c[0] + (ahora - c[1]) * rps)
            c[1] = ahora
            if c[0] < 1:
                return "Demasiadas peticiones. Espera un momento.", 429, {"Retry-After": "5"}
            c[0] -= 1
            if len(cubos) > 50000:
                cubos.clear()

    @app.after_request
    def _cabeceras(r):
        r.headers["X-Content-Type-Options"] = "nosniff"
        r.headers["X-Frame-Options"] = "DENY"
        r.headers["Referrer-Policy"] = "same-origin"
        r.headers["Content-Security-Policy"] = cabecera_csp
        return r

    @app.errorhandler(413)
    def _grande(_):
        return "Petición demasiado grande.", 413
