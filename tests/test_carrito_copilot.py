"""Tests parametrizados para calcular_total con casos positivos, negativos y de borde."""

import pytest
from carrito import calcular_total, CUPONES


class TestCalcularTotal:
    """Tests para la función calcular_total."""

    @pytest.mark.parametrize("items,cupon,expected", [
        # Casos positivos: compras válidas
        (
            [{"precio": 50, "cantidad": 2}],
            None,
            100 + 15,  # subtotal=100, envío=15 (porque subtotal=100 no es > 100)
        ),
        (
            [{"precio": 60, "cantidad": 2}],
            None,
            120,  # subtotal=120, envío=0 (porque subtotal > 100)
        ),
        (
            [{"precio": 30, "cantidad": 1}, {"precio": 40, "cantidad": 2}],
            None,
            110,  # subtotal=110, envío=0
        ),
        (
            [{"precio": 50, "cantidad": 1}],
            "BIENVENIDA",
            45 + 15,  # subtotal=50, descuento 10%=5, final=45, envío=15
        ),
        (
            [{"precio": 100, "cantidad": 1}],
            "VERANO",
            75 + 15,  # subtotal=100, descuento 25%=25, final=75, envío=15
        ),
        (
            [{"precio": 200, "cantidad": 1}],
            "VIP",
            50 + 15,  # subtotal=200, descuento monto=150, final=50, envío=15
        ),
        (
            [{"precio": 100, "cantidad": 2}],
            "VERANO",
            150,  # subtotal=200, descuento 25%=50, final=150, envío=0 (>100)
        ),
    ])
    
    def test_calcular_total_positivos(self, items, cupon, expected):
        """Test de casos positivos con y sin cupón."""
        resultado = calcular_total(items, cupon)
        assert resultado == expected

    @pytest.mark.parametrize("items,cupon", [
        # Casos negativos: inputs inválidos
        (
            [{"precio": 50}],  # falta cantidad
            None,
        ),
        (
            [{"cantidad": 2}],  # falta precio
            None,
        ),
    ])
    def test_calcular_total_negativos(self, items, cupon):
        """Test de casos negativos que deben lanzar excepciones."""
        with pytest.raises(KeyError):
            calcular_total(items, cupon)

    @pytest.mark.parametrize("items,cupon,expected", [
        # Casos sin error aunque sean casos "edge": lista vacía, cupón inválido
        ([], None, 15),  # lista vacía: subtotal=0, envío=15
        (
            [{"precio": 50, "cantidad": 2}],
            "INVALIDO",  # cupón no existe, es ignorado
            100 + 15,  # subtotal=100, envío=15 (sin descuento)
        ),
    ])
    def test_calcular_total_sin_error(self, items, cupon, expected):
        """Test de casos que NO lanzan excepciones."""
        resultado = calcular_total(items, cupon)
        assert resultado == expected

    @pytest.mark.parametrize("items,cupon,expected", [
        # Casos de borde: valores límite
        (
            [{"precio": 0.01, "cantidad": 1}],
            None,
            0.01 + 15,  # monto mínimo positivo
        ),
        (
            [{"precio": 100, "cantidad": 1}],
            None,
            100 + 15,  # subtotal exacto en límite (no > 100, envío incluido)
        ),
        (
            [{"precio": 100.01, "cantidad": 1}],
            None,
            100.01,  # subtotal apenas > 100 (sin envío)
        ),
        (
            [{"precio": 100, "cantidad": 1}],
            "BIENVENIDA",
            90 + 15,  # 100 - 10% = 90, envío=15
        ),
        (
            [{"precio": 160, "cantidad": 1}],
            "VIP",
            10 + 15,  # 160 - 150 = 10, envío=15
        ),
        (
            [{"precio": 1, "cantidad": 1}],
            "BIENVENIDA",
            0.9 + 15,  # 1 - 10% = 0.9, envío=15
        ),
    ])
    def test_calcular_total_borde(self, items, cupon, expected):
        """Test de casos de borde con valores límite."""
        resultado = calcular_total(items, cupon)
        assert resultado == expected

    @pytest.mark.parametrize("items,cupon", [
        # Casos con None
        (None, None),  # items es None
    ])
    def test_calcular_total_error_none(self, items, cupon):
        """Test de error cuando items es None."""
        with pytest.raises((TypeError, AttributeError)):
            calcular_total(items, cupon)
