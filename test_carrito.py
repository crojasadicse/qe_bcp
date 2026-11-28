from decimal import Decimal

import pytest

from app.carrito import calcular_total


def test_total_sin_cupon_paga_envio():
    items = [{"nombre": "Libro", "precio": 40, "cantidad": 1}]
    assert calcular_total(items) == Decimal("55")


def test_total_conserva_precision_decimal():
    items = [
        {"nombre": "Polo", "precio": 39.9, "cantidad": 2},
        {"nombre": "Gorra", "precio": 25, "cantidad": 1},
    ]

    assert calcular_total(items) == Decimal("104.8")


@pytest.mark.parametrize(
    ("precio", "esperado"),
    [(Decimal("100"), Decimal("115")), (Decimal("100.01"), Decimal("100.01"))],
)
def test_envio_conserva_el_umbral_estricto(precio, esperado):
    items = [{"nombre": "Producto", "precio": precio, "cantidad": 1}]

    assert calcular_total(items) == esperado


def test_cupon_porcentual_se_aplica_antes_de_calcular_envio():
    items = [{"nombre": "Producto", "precio": 100, "cantidad": 1}]

    assert calcular_total(items, "VERANO") == Decimal("90")


def test_cupon_de_monto_fijo_conserva_su_descuento():
    items = [{"nombre": "Producto", "precio": 200, "cantidad": 1}]

    assert calcular_total(items, "VIP") == Decimal("65")


def test_cupon_desconocido_se_ignora():
    items = [{"nombre": "Producto", "precio": 40, "cantidad": 1}]

    assert calcular_total(items, "NO_EXISTE") == Decimal("55")
