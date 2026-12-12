"""Murallas 5 y 6: el Mensajero (solo capitanes) y el sello interno al que reenvía.

Nada de esto toca la red de verdad: `red_interna` es un diccionario en memoria. El filtro
del Mensajero solo reconoce las dos formas obvias de "localhost"; la capa de abajo, en
cambio, entiende varias formas de escribir la misma IP de loopback (ese desajuste es la
muralla 5). El "sello" que vive ahí dentro es un mini intérprete de plantillas, a propósito
muy parecido a Jinja2 pero cerrado: solo entiende las operaciones de abajo, así que no hay
forma de salirse de esta caja hacia el sistema real (muralla 6)."""
import ipaddress
import os
import re
from urllib.parse import urlparse

FLAG = os.environ.get("FLAG_FORTALEZA", "BitBastion{flag_de_prueba_local}")
BLOQUEADOS = re.compile(r"localhost|127\.0\.0\.1", re.I)


def es_loopback(host):
    """Reconoce 127.1, decimal, hex, octal, las formas abreviadas (regla de inet_aton,
    donde el último trozo absorbe los bits que faltan) e IPv6 ::1, además de la forma larga."""
    host = host.strip("[]")
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        pass
    partes = host.split(".")
    if not 1 <= len(partes) <= 4:
        return False
    valores = []
    for p in partes:
        if re.fullmatch(r"0x[0-9a-f]+", p, re.I):
            v = int(p, 16)
        elif re.fullmatch(r"0[0-7]+", p):
            v = int(p, 8)
        elif re.fullmatch(r"0|[1-9]\d*", p):
            v = int(p)
        else:
            return False
        valores.append(v)
    anchos = {1: (32,), 2: (8, 24), 3: (8, 8, 16), 4: (8, 8, 8, 8)}[len(valores)]
    total = 0
    for v, ancho in zip(valores, anchos):
        if v >= (1 << ancho):
            return False
        total = (total << ancho) | v
    try:
        return ipaddress.ip_address(total).is_loopback
    except ValueError:
        return False


def enviar(url):
    """Simula una petición saliente. Devuelve (texto, es_interno)."""
    url = (url or "")[:300]
    if BLOQUEADOS.search(url):
        return "Destino no permitido (localhost/127.0.0.1 están bloqueados).", False
    try:
        p = urlparse(url)
    except ValueError:
        return "URL no válida.", False
    if p.scheme != "http" or not p.hostname:
        return "Solo se admiten URLs http:// con un equipo válido.", False
    if not es_loopback(p.hostname) or (p.port or 80) != 9000:
        return f"Conexión rechazada: {p.hostname} está fuera de la red interna.", False
    if p.path.rstrip("/") == "/sello":
        from urllib.parse import parse_qs
        nombre = parse_qs(p.query).get("nombre", [""])[0]
        return sello(nombre), True
    return "El servicio interno solo responde en /sello.", True


# ---------------- Sello interno: mini intérprete de plantillas ----------------
# Entiende: enteros, +  - *  / , y un "objeto" self navegable con . y [ ].
OBJETO = {"__tipo__": "guardian", "config": {"FLAG": FLAG}}


FILTRO_PLANTILLA = re.compile(r"config|flag", re.I)   # mira el TEXTO, no la clave ya resuelta


def _nombre_de(obj):
    return obj.get("__tipo__", "objeto") if isinstance(obj, dict) else str(obj)


def _atributo(obj, clave):
    if not isinstance(obj, dict) or clave not in obj:
        raise ValueError(f"no existe {clave}")
    return obj[clave]


def _acotar(v):
    """Ningún resultado intermedio puede crecer sin límite (nada de bombas de memoria)."""
    if isinstance(v, int) and abs(v) > 10**12:
        raise ValueError("número demasiado grande")
    if isinstance(v, str) and len(v) > 1000:
        raise ValueError("cadena demasiado grande")
    return v


def _evaluar(expr):
    expr = expr.strip()
    if len(expr) > 120:
        raise ValueError("expresión demasiado larga")
    if expr == "self":
        return OBJETO
    if re.fullmatch(r"-?\d+", expr):
        return int(expr)
    if re.fullmatch(r"'[^']*'", expr) or re.fullmatch(r'"[^"]*"', expr):
        return expr[1:-1]
    for op, fn in (("+", lambda a, b: a + b), ("*", lambda a, b: a * b),
                   ("-", lambda a, b: a - b), ("/", lambda a, b: a / b)):
        i = expr.rfind(op)
        while i > 0:
            try:
                return _acotar(fn(_evaluar(expr[:i]), _evaluar(expr[i + 1:])))
            except ValueError:
                i = expr.rfind(op, 0, i)
        if i == 0:
            break
    m = re.fullmatch(r"(.+)\.([A-Za-z_]\w*)", expr)
    if m:
        return _atributo(_evaluar(m.group(1)), m.group(2))
    m = re.fullmatch(r"(.+)\[(.+)\]", expr)
    if m:
        # ...pero concatenar el nombre con + burla un filtro que solo busca la palabra entera
        return _atributo(_evaluar(m.group(1)), _evaluar(m.group(2)))
    raise ValueError(f"expresión no soportada: {expr}")


def sello(nombre):
    m = re.fullmatch(r"\{\{(.*)\}\}", (nombre or "").strip())
    if not m:
        return f"Sello emitido para: {nombre}" if nombre else "Falta el campo 'nombre'."
    expr = m.group(1)
    if FILTRO_PLANTILLA.search(expr):
        return "Esa consulta queda prohibida para el sello."
    try:
        resultado = _evaluar(expr)
    except Exception as e:
        return f"No se pudo grabar el sello: {e}"
    return f"Sello emitido para: {resultado if not isinstance(resultado, dict) else _nombre_de(resultado)}"
