"""Reto: SSTI (inyección en plantilla del lado del servidor). El generador de tarjetas mete tu
nombre DENTRO de la plantilla y luego evalúa las expresiones {{ ... }}. El motor es propio y NO
ejecuta Python: solo constantes, aritmética y acceso a los objetos del contexto (dicts). Pero el
contexto incluye un objeto 'config' con un secreto."""
import ast
import operator
import os
import re

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_PLANTILLA", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("plantilla", __name__, url_prefix="/plantilla")

CONTEXTO = {"club": "BitBastion", "anio": 2026,
            "config": {"entorno": "produccion", "debug": False, "FLAG": FLAG}}


def _pagina(titulo, cuerpo, reto, intro=""):
    return pagina(titulo, cuerpo, reto, intro)
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow}


def _ev(n):
    if isinstance(n, ast.Expression):
        return _ev(n.body)
    if isinstance(n, ast.Constant):
        return n.value
    if isinstance(n, ast.Name):
        return CONTEXTO[n.id]
    if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
        return _OPS[type(n.op)](_ev(n.left), _ev(n.right))
    if isinstance(n, ast.Attribute):
        base = _ev(n.value)
        if isinstance(base, dict):
            return base[n.attr]           # solo dicts: nada de getattr sobre objetos arbitrarios
        raise ValueError("acceso no permitido")
    if isinstance(n, ast.Subscript):
        return _ev(n.value)[_ev(n.slice)]
    raise ValueError("expresión no permitida")


def render(plantilla):
    def repl(m):
        try:
            return str(_ev(ast.parse(m.group(1).strip(), mode="eval")))
        except Exception as e:
            return f"[error: {e}]"
    return re.sub(r"\{\{(.*?)\}\}", repl, plantilla)


@bp.route("/")
def index():
    nombre = request.args.get("nombre", "amigo")
    plantilla = f"¡Hola, {nombre}! Bienvenido a {{{{ club }}}} ({{{{ anio }}}})."
    salida = render(plantilla)
    cuerpo = ventana("tarjeta", f"""<form method="get" action="/plantilla/">
      <label>Tu nombre<input name="nombre" value="{escape(nombre)}" autocomplete="off" style="width:100%"></label>
      <button class="btn primary">Generar tarjeta</button>
    </form>
    <div class="tarjeta"><pre>{escape(salida)}</pre></div>""")
    intro = ("El sistema genera una tarjeta de bienvenida con tu nombre. ¿Y si tu 'nombre' fuera "
             "una expresión? Prueba con <code>{{ 7*7 }}</code>.")
    return _pagina("Tarjeta de bienvenida", cuerpo, "plantilla", intro)
