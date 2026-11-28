"""Carrito de compras de la tienda online.

CÓDIGO DE PRÁCTICA: contiene problemas de calidad a propósito.
No lo corrijas antes de hacer los ejercicios.
"""

CUPONES = {
    "BIENVENIDA": ("porcentaje", 10),
    "VERANO": ("porcentaje", 25),
    "VIP": ("monto", 150),
}




def calcular_subtotal(items):
    total = 0
    for i in items:
        total = total + i["precio"] * i["cantidad"]
    return total


def calcular_total(items, cupon=None):
    subtotal = calcular_subtotal(items)
    if cupon != None:
        if cupon in CUPONES:
            tipo, valor = CUPONES[cupon]
            if tipo == "porcentaje":
                subtotal = subtotal - subtotal * valor / 100
            else:
                subtotal = subtotal - valor
    if subtotal > 100:
        envio = 0
    else:
        envio = 15
    return subtotal + envio


def resumen(items, cupon=None):
    try:
        total = calcular_total(items, cupon)
        return "Total a pagar: S/ " + str(total)
    except:
        return "Error"
