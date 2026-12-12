"""Marco visual común de los retos web (mismo aspecto que la plataforma).

Fuente única: web/_comun/marco.py y web/_comun/tema/ (se copian a cada reto con ../sincronizar.py).
Los recursos se sirven desde /_tema/; la CSP no permite <style> ni <script> en línea.
"""
from pathlib import Path

from flask import send_from_directory
from markupsafe import escape

TEMA = Path(__file__).resolve().parent / "tema"


def pagina(titulo, cuerpo, reto, intro="", css="/_tema/estilo.css", js="/_tema/tema.js"):
    """Página completa. `titulo`, `reto` e `intro` son texto; `cuerpo` es HTML ya escapado."""
    intro = f"<p>{escape(intro)}</p>" if intro else ""
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(titulo)} · BitBastion</title>
<link rel="icon" type="image/svg+xml" href="/_tema/logo.svg">
<script src="{js}"></script>
<link rel="stylesheet" href="{css}">
</head><body>
<nav class="navbar"><div class="wrap">
  <span class="brand"><img src="/_tema/logo.svg" alt="" width="26" height="33"><span><em>Bit</em>Bastion</span></span>
  <div class="links"><button id="tema" class="tema" type="button" aria-label="Cambiar entre modo claro y oscuro">claro</button></div>
</div></nav>
<header class="wrap jumbo"><span class="eyebrow">web/{escape(reto)}</span><h1>{escape(titulo)}</h1>{intro}</header>
<main class="wrap">
{cuerpo}
</main></body></html>"""


def ventana(nombre, contenido):
    """Panel oscuro tipo terminal. `contenido` es HTML ya escapado."""
    return f'<section class="ventana" data-titulo="bitbastion: ~/{escape(nombre)}">{contenido}</section>'


def registrar(app, reto):
    """Sirve /_tema/ y pone una página 404 con el mismo aspecto."""

    @app.route("/_tema/<path:archivo>")
    def _tema(archivo):
        return send_from_directory(TEMA, archivo, max_age=3600)

    @app.errorhandler(404)
    def _no_existe(_):
        cuerpo = ventana("404", "<p>Aquí no hay nada.</p><p><a href=\"/\">← Volver al inicio</a></p>")
        return pagina("404", cuerpo, reto), 404
