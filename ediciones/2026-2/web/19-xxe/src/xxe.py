"""Reto: XXE (XML External Entity). Un importador de socios procesa XML y resuelve las
entidades declaradas en el DOCTYPE, incluidas las externas (SYSTEM "file://..."). Definiendo
una entidad que apunte a un archivo del servidor se filtra su contenido.
TODO SIMULADO: no se usa ningún parser XML real; un mini-resolvedor propio sustituye las
entidades sobre un sistema de archivos FICTICIO (un dict). Sin recursión (sin 'billion laughs')."""
import os
import re

from flask import Blueprint, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_XXE", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("xxe", __name__, url_prefix="/xxe")


def _pagina(titulo, cuerpo, reto, intro=""):
    return pagina(titulo, cuerpo, reto, intro)

FS = {
    "/etc/passwd": "root:x:0:0:root:/root:/bin/bash\nclub:x:1000:1000::/home/club:/bin/sh\n",
    "/etc/club/flag.txt": FLAG,
    "/home/club/notas.txt": "comprar café para la reunión del club",
}

EJEMPLO = ('<?xml version="1.0"?>\n<socio>\n  <nombre>Ana</nombre>\n'
           '  <rol>recluta</rol>\n</socio>')


def resolver_entidades(xml):
    ents = {}
    m = re.search(r"<!DOCTYPE[^\[]*\[(.*?)\]>", xml, re.S)
    if m:
        bloque = m.group(1)
        for nombre, uri in re.findall(r'<!ENTITY\s+(\w+)\s+SYSTEM\s+"([^"]+)">', bloque):
            if uri.startswith("file://"):
                ruta = uri[len("file://"):]
                if not ruta.startswith("/"):
                    ruta = "/" + ruta
                ents[nombre] = FS.get(ruta, f"[no se pudo leer {ruta}]")
            else:
                ents[nombre] = f"[protocolo no soportado: {uri}]"
        for nombre, lit in re.findall(r'<!ENTITY\s+(\w+)\s+"([^"]*)">', bloque):
            ents.setdefault(nombre, lit)
    cuerpo = re.sub(r"<!DOCTYPE.*?\]>", "", xml, flags=re.S)
    cuerpo = re.sub(r"&(\w+);", lambda mm: ents.get(mm.group(1), mm.group(0)), cuerpo)  # una sola pasada
    return cuerpo


def campo(xml, tag):
    m = re.search(rf"<{tag}>(.*?)</{tag}>", xml, re.S)
    return m.group(1).strip() if m else ""


FORM = ventana("importar socio", f"""<form method="post" action="/xxe/import">
  <label>Ficha del socio (XML)
    <textarea name="xml" rows="8" style="width:100%;font-family:var(--mono)">{escape(EJEMPLO)}</textarea>
  </label>
  <button class="btn primary">Importar</button>
</form>""")


@bp.route("/")
def index():
    intro = ("Pega la ficha XML de un socio y el sistema la importa. El procesador de XML es "
             "'completo': admite definiciones de tipo (DOCTYPE) y entidades.")
    return _pagina("Importar socios (XML)", FORM, "xxe", intro)


@bp.route("/import", methods=["POST"])
def importar():
    ct = request.content_type or ""
    xml = request.get_data(as_text=True) if "xml" in ct and "form" not in ct else request.form.get("xml", "")
    try:
        resuelto = resolver_entidades(xml)
        nombre, rol = campo(resuelto, "nombre"), campo(resuelto, "rol")
    except Exception:
        nombre = rol = ""
    if not nombre:
        cuerpo = ventana("resultado", "<div class='alert err'>No se pudo leer la ficha. "
                                      "¿Falta la etiqueta &lt;nombre&gt;?</div>")
    else:
        cuerpo = ventana("resultado", f"<div class='alert ok'>Socio importado.</div>"
                                      f"<p><b>Nombre:</b> {escape(nombre)}</p>"
                                      f"<p><b>Rol:</b> {escape(rol or '—')}</p>")
    return _pagina("Importación", cuerpo, "xxe")
