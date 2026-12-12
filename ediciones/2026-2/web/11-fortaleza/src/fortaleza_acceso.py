"""Muralla 4: el pase de guardia. JWT propio (ver web/10-pase) con una vuelta más: la
cabecera trae `kid` (qué archivo de llave usar) y el servidor no comprueba que ese archivo
siga dentro de la carpeta de llaves — el mismo descuido de web/08-archivos, aplicado aquí."""
import base64
import hashlib
import hmac
import json
import posixpath

SECRETO_REAL = hashlib.sha256(b"fortaleza-llave-real-nunca-expuesta").digest()
CARPETA_LLAVES = "/fortaleza/llaves"
ARCHIVOS = {   # mismo diccionario "sistema de archivos" que 08-archivos, con rutas absolutas
    f"{CARPETA_LLAVES}/guardia.key": SECRETO_REAL,
    "/fortaleza/publico/estandarte.txt": (
        "*** BASTION DEL CLUB ***\nQuien porte este estandarte responde ante la guardia.\n"
    ).encode(),
}


def b64(d):
    return base64.urlsafe_b64encode(d if isinstance(d, bytes) else
                                    json.dumps(d, separators=(",", ":")).encode()).decode().rstrip("=")


def des_b64(t):
    return base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))


def crear_pase(usuario, rango):
    cabecera = {"alg": "HS256", "kid": f"{CARPETA_LLAVES}/guardia.key"}
    mensaje = f"{b64(cabecera)}.{b64({'usuario': usuario, 'rango': rango})}"
    firma = b64(hmac.new(SECRETO_REAL, mensaje.encode(), hashlib.sha256).digest())
    return f"{mensaje}.{firma}"


def leer_pase(token):
    """Datos del pase si la firma es válida con la llave que su propio `kid` señala; si no, None."""
    try:
        cab64, cuerpo64, firma = token.split(".")
        cabecera = json.loads(des_b64(cab64))
        if cabecera.get("alg") != "HS256":
            return None
        kid = str(cabecera.get("kid", ""))[:200]
        # BUG: se arma la ruta y se normaliza, pero nunca se exige que siga bajo CARPETA_LLAVES
        ruta = posixpath.normpath(posixpath.join(CARPETA_LLAVES, kid))
        llave = ARCHIVOS.get(ruta)
        if llave is None:
            return None
        esperada = b64(hmac.new(llave, f"{cab64}.{cuerpo64}".encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(firma, esperada):
            return None
        datos = json.loads(des_b64(cuerpo64))
        return datos if isinstance(datos, dict) and "rango" in datos else None
    except Exception:
        return None
