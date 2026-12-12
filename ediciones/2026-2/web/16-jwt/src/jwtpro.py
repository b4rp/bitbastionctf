"""Reto: JWT con confusión de algoritmo RS256 -> HS256.
El servidor firma los pases con RS256 (RSA, clave privada) y publica su clave PÚBLICA.
Bug clásico: al verificar, si el token dice alg=HS256, usa la clave pública (el PEM)
como secreto HMAC. Como el PEM es público, el atacante forja un token HS256 válido.
RSA implementado en Python puro (no hay librerías de cripto en el venv). Nada se ejecuta:
solo aritmética modular y HMAC."""
import base64
import hashlib
import hmac
import json
import os
import textwrap

from flask import Blueprint, Response, make_response, request
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_JWT", "BitBastion{flag_de_prueba_local}")
bp = Blueprint("jwtpro", __name__, url_prefix="/jwt")


def _pagina(titulo, cuerpo, reto, intro=""):
    return pagina(titulo, cuerpo, reto, intro)

# --- Par RSA 1024-bit generado offline (reproducible). Solo para el CTF. ---
N = 173004330017197345410737844809512531207714937083590812504057829330713257914024425462137140794091541504137639416334617838288767209525331066014767188289266182489325304886603652068662785626506970387842226075069587878415701781585432045098580458933625826596406011184810095897675269336851422894368617707170705642597
D = 14260179604695058667757233893235678984147521096869822682559781406602575938043547100820373751768962680704816029525910639218089330696489592422780602577759369145545274774615939530823149536597786013308755409967784638665656154517202765172193351955399083664177326288955749096678121459771974473808837474818655935169
E = 65537
K = (N.bit_length() + 7) // 8                       # 128 bytes
PREFIJO_SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")


def _der_len(n):
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def _der_int(x):
    b = x.to_bytes((x.bit_length() + 7) // 8 or 1, "big")
    if b[0] & 0x80:
        b = b"\x00" + b
    return b"\x02" + _der_len(len(b)) + b


def _pem_publica():
    contenido = _der_int(N) + _der_int(E)              # RSAPublicKey ::= SEQUENCE { n, e }
    der = b"\x30" + _der_len(len(contenido)) + contenido
    b64 = "\n".join(textwrap.wrap(base64.b64encode(der).decode(), 64))
    return f"-----BEGIN RSA PUBLIC KEY-----\n{b64}\n-----END RSA PUBLIC KEY-----\n"


PEM = _pem_publica()


def b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def b64u_dec(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _pkcs1(sig_input):
    dig = hashlib.sha256(sig_input).digest()
    t = PREFIJO_SHA256 + dig
    return b"\x00\x01" + b"\xff" * (K - 3 - len(t)) + b"\x00" + t


def firmar(payload):
    h = b64u(json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode())
    p = b64u(json.dumps(payload, separators=(",", ":")).encode())
    si = f"{h}.{p}".encode()
    s = pow(int.from_bytes(_pkcs1(si), "big"), D, N).to_bytes(K, "big")
    return f"{h}.{p}.{b64u(s)}"


def verificar(token):
    try:
        h_b, p_b, s_b = token.split(".")
        cab = json.loads(b64u_dec(h_b))
        si = f"{h_b}.{p_b}".encode()
        firma = b64u_dec(s_b)
        alg = cab.get("alg")
        if alg == "RS256":
            m = pow(int.from_bytes(firma, "big"), E, N).to_bytes(K, "big")
            ok = hmac.compare_digest(m, _pkcs1(si))
        elif alg == "HS256":
            # BUG: valida con HMAC usando la clave PÚBLICA (el PEM) como secreto.
            esperada = hmac.new(PEM.encode(), si, hashlib.sha256).digest()
            ok = hmac.compare_digest(esperada, firma)
        else:
            return None
        return json.loads(b64u_dec(p_b)) if ok else None
    except Exception:
        return None


@bp.route("/")
def index():
    intro = ("Al entrar recibes un <b>pase de visitante</b> firmado (cookie <code>pase</code>). "
             "El panel <code>/jwt/panel</code> es solo para el <code>admin</code>. "
             "La clave pública del servidor está publicada en <code>/jwt/clave.pem</code>.")
    cuerpo = ventana("pase", """<p>Tu pase actual te identifica como <b>socio</b>. Para ver la flag
      necesitas un pase con <code>rol: admin</code>.</p>
      <ul>
        <li>Clave pública del emisor: <a href="/jwt/clave.pem">/jwt/clave.pem</a></li>
        <li>Panel protegido: <a href="/jwt/panel">/jwt/panel</a> (lee la cookie <code>pase</code>
            o la cabecera <code>Authorization: Bearer &lt;token&gt;</code>)</li>
      </ul>
      <p class="mut">Los pases son JWT. El emisor firma con RS256. ¿Confiará el verificador en lo
      que diga la cabecera del token sobre <em>cómo</em> validarlo?</p>""")
    resp = make_response(_pagina("Pase del club", cuerpo, "jwt", intro))
    resp.set_cookie("pase", firmar({"usuario": "visitante", "rol": "socio"}),
                    httponly=True, samesite="Lax")
    return resp


@bp.route("/clave.pem")
def clave():
    return Response(PEM, mimetype="text/plain")


@bp.route("/panel")
def panel():
    auth = request.headers.get("Authorization", "")
    token = auth[7:].strip() if auth.startswith("Bearer ") else None
    token = token or request.args.get("token") or request.cookies.get("pase")
    datos = verificar(token) if token else None
    if not datos:
        cuerpo = ventana("panel", "<div class='alert err'>Pase inválido o ausente.</div>")
    elif datos.get("rol") == "admin":
        from markupsafe import escape
        cuerpo = ventana("panel", f"<p>Pase de <b>admin</b> aceptado.</p>"
                                  f"<span class='flag'>{escape(FLAG)}</span>")
    else:
        from markupsafe import escape
        cuerpo = ventana("panel", f"<div class='alert err'>Tu pase es de rol "
                                  f"<b>{escape(str(datos.get('rol')))}</b>. El panel es solo para admin.</div>")
    return _pagina("Panel", cuerpo, "jwt")
