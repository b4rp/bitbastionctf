"""Reto: lógica de negocio. La cantidad solo se valida en el navegador."""
import os

from flask import Blueprint, flash, get_flashed_messages, redirect, request, session, url_for
from markupsafe import escape

from marco import pagina, ventana

FLAG = os.environ.get("FLAG_TIENDA", "BitBastion{flag_de_prueba_local}")
SALDO_INICIAL = 100
PRODUCTOS = {"sticker": ("Sticker del club", 10), "parche": ("Parche bordado", 25),
             "taza": ("Taza BitBastion", 60), "flag": ("La flag", 5000)}
bp = Blueprint("tienda", __name__, url_prefix="/tienda")


@bp.route("/")
def index():
    saldo = session.get("saldo", SALDO_INICIAL)
    avisos = "".join(f"<div class='alert {c}'>{escape(m)}</div>"
                     for c, m in get_flashed_messages(with_categories=True))
    filas = ""
    for clave, (nombre, precio) in PRODUCTOS.items():
        extra = " readonly" if clave == "flag" else ""
        filas += (f"<form method='post' class='producto fila'><span><b>{nombre}</b><br><small>{precio} BitCoins</small></span>"
                  f"<input type='hidden' name='producto' value='{clave}'>"
                  f"<input type='number' name='cantidad' value='1' min='1' max='10' aria-label='Cantidad'{extra}>"
                  "<button class='btn sm'>Comprar</button></form>")
    contenido = (f"<p class='mut'>Tu saldo</p><p class='saldo'>{saldo} BitCoins</p>{filas}"
                 f"<form method='post' action='{url_for('tienda.reiniciar')}'><p><button class='btn sm'>Empezar de nuevo</button></p></form>")
    premio = ""
    if session.get("flag"):
        premio = ventana("compra", f"<p>Gracias por tu compra:</p><span class='flag'>{escape(FLAG)}</span>")
    return pagina("BitTienda", avisos + premio + ventana("tienda", contenido), "tienda",
                  f"La tienda oficial del club. Los nuevos reciben {SALDO_INICIAL} BitCoins.")


@bp.route("/", methods=["POST"])
def comprar():
    clave = request.form.get("producto", "")
    try:
        cantidad = int(request.form.get("cantidad", "")[:8])
    except ValueError:
        cantidad = 0
    saldo = session.get("saldo", SALDO_INICIAL)
    if clave not in PRODUCTOS or cantidad == 0 or abs(cantidad) > 1000:
        flash("Pedido no válido.", "err")
    elif clave == "flag" and cantidad != 1:
        flash("La flag es única: solo se vende de una en una.", "err")
    elif (total := PRODUCTOS[clave][1] * cantidad) > saldo:   # BUG: nunca se exige cantidad > 0
        flash("Saldo insuficiente.", "err")
    else:
        session["saldo"] = min(saldo - total, 10**9)
        if clave == "flag":
            session["flag"] = True
        flash(f"Pedido confirmado: {cantidad} × {PRODUCTOS[clave][0]} (total {total}).", "ok")
    return redirect(url_for("tienda.index"))


@bp.route("/reiniciar", methods=["POST"])
def reiniciar():
    session.clear()
    return redirect(url_for("tienda.index"))
