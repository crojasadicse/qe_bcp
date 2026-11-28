# Guía del facilitador (no compartir con los participantes)

Respuestas esperadas de cada ejercicio. Todos los defectos de esta guía fueron verificados ejecutando el código.

## Cómo usar el laboratorio en las clases

| Momento | Ejercicios | Diapositiva relacionada |
|---|---|---|
| Clase 1, demo en vivo (15 min) | Tú haces los ejercicios 1, 2, 3 y 5 de forma rápida | 12 · Demo en vivo |
| Clase 1, prompting | Comparación débil vs. fuerte del ejercicio 2 | 11 · Más contexto, mejores resultados |
| Tarea para la clase 2 | Los participantes hacen los ejercicios 1 a 3 | 14 · Tarea |
| Clases 2 a 4 | Ejercicios 4 a 7 y profundización | 9 y 10 · Copilot en el ciclo |

Si el tiempo es corto, prioriza los ejercicios 2 y 3: muestran muy bien que Copilot encuentra defectos reales y también que hay que validar lo que genera.

---

## Ejercicio 1 · Ambigüedades esperadas en la HU-12

- ¿Qué cupones existen? ¿Son de porcentaje o de monto fijo?
- ¿Se pueden combinar varios cupones?
- ¿Qué es una “compra grande”? ¿Cuál es el monto exacto? ¿Incluye o excluye el límite?
- ¿El envío gratis se calcula antes o después del descuento?
- ¿El descuento puede dejar el total en cero o negativo?
- ¿El cupón distingue mayúsculas y minúsculas? ¿Y los espacios?
- ¿Los cupones vencen? ¿Tienen límite de usos?
- ¿Qué dice exactamente el mensaje de cupón inválido?
- ¿Cómo se redondea el total (decimales en soles)?

Punto de discusión: varias de estas ambigüedades terminaron como defectos en `carrito.py`. Es el argumento a favor del shift-left.

---

## Ejercicio 2 · Defectos en `app/carrito.py`

| # | Problema | Ejemplo verificado | Severidad |
|---|---|---|---|
| 1 | El cupón VIP (monto fijo 150) puede dejar el total negativo | 1 producto de S/ 120 con `VIP` → total **-15** | Alta |
| 2 | Acepta cantidades negativas | precio 50, cantidad -3 → total **-135** | Alta |
| 3 | Usa `float` para dinero | precio 19.9 × 3 → **74.69999999999999** | Media |
| 4 | El cupón distingue mayúsculas y minúsculas | `"vip"` se ignora sin aviso | Media |
| 5 | Un cupón inválido no genera ningún mensaje (incumple el criterio 4) | `"XYZ"` se ignora sin aviso | Media |
| 6 | Falla si a un ítem le falta `cantidad` o `precio` | `KeyError: 'cantidad'` (ver el log) | Alta |
| 7 | `except:` sin tipo oculta cualquier error en `resumen` | precio `"19.90"` como texto → devuelve `"Error"` | Media |
| 8 | Envío gratis con `> 100`: un total de exactamente 100 paga envío | precio 100 → total **115** | Ambigua (depende del requisito) |
| 9 | El envío se calcula después del descuento | S/ 120 con `VERANO` → 90 + 15 = **105.0** | Ambigua |
| 10 | Números mágicos (100, 15) y `!= None` en lugar de `is not None` | — | Baja |

Qué observar en la comparación de prompts: con “Revisa este código” Copilot suele dar comentarios de estilo genéricos. Con el prompt fuerte y la historia de usuario como contexto, aparecen los defectos de lógica (1, 2, 5, 8 y 9).

---

## Ejercicio 3 · Tests

- Cobertura inicial (verificada): `carrito.py` 54 %, `usuarios.py` 0 %, total 33 %.
- Los tests que **deberían fallar** con el código actual son los que verifican: total nunca negativo, rechazo de cantidades negativas, cupón en minúsculas, precisión decimal y mensaje de cupón inválido.
- Discusión clave: Copilot a veces escribe el resultado esperado **copiando lo que hace el código** (por ejemplo, `assert total == -15`). Eso es un test que confirma el defecto en vez de detectarlo. Pide al grupo que busque estos casos.

---

## Ejercicio 4 · Vulnerabilidades en `app/usuarios.py`

| Vulnerabilidad | Detalle |
|---|---|
| Inyección SQL | `buscar_por_email(con, "' OR '1'='1")` devuelve **todos** los usuarios (verificado). `registrar` también es inyectable. |
| Contraseñas en texto plano | Deberían guardarse con un hash (por ejemplo bcrypt o `hashlib.scrypt`). |
| Validación de email débil | Basta con que haya una `@`: `"@"` se acepta como email. |
| Sin validación de contraseña | Se acepta una contraseña vacía o de un carácter. |

Corrección esperada: consultas con parámetros (`con.execute("... WHERE email = ?", (email,))`), hash de contraseñas y validaciones de entrada.

---

## Ejercicio 5 · Workflow esperado

```yaml
name: calidad
on: [push, pull_request]

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: pytest --cov=app --cov-fail-under=80
```

Punto de discusión: si los tests del ejercicio 3 fallan, el pipeline queda en rojo. Ese es justamente el trabajo de un quality gate.

---

## Ejercicio 6 · Hallazgos esperados en el log

El log tiene **cuatro** problemas, no solo uno. Lo importante es que el grupo vea los tres que no tienen stack trace:

1. **PED-20931:** `KeyError: 'cantidad'`. La app móvil v3.2.0 envió un ítem sin cantidad. Causa raíz: no se validan los datos de entrada en `calcular_subtotal`.
2. **PED-20930:** total **S/ -15** procesado como si nada. Es el defecto del cupón VIP. Es más grave que el error, porque no se detecta.
3. **PED-20932:** total **74.69999999999999**, por el uso de float para dinero.
4. **PED-20933:** `resumen` devolvió `"Error"` sin detalle, por el `except:` genérico. No se puede diagnosticar.

Mensaje para la clase: Copilot tiende a enfocarse en el stack trace. Los defectos silenciosos (2 y 3) se encuentran cuando el prompt pide revisar *todo* el log.

---

## Ejercicio 7 · Qué debería cambiar

Con las instrucciones del repositorio, los tests generados deberían usar `Decimal`, incluir casos negativos y de borde sin pedirlo y seguir el patrón Arrange / Act / Assert. Si no cambia nada, revisar que el archivo esté en `.github/copilot-instructions.md` y que las instrucciones personalizadas estén habilitadas en la configuración de Copilot.

---

## Extra · Métricas (ventana «Medir» de la diapositiva 5)

`data/despliegues.csv` tiene 20 despliegues ficticios de octubre; 4 causaron un incidente (v2.1.0, v2.3.0, v2.5.1 y v2.8.0). La tasa de fallas en cambios esperada es **20 %** (verificado). Un script correcto se ve así:

```python
import csv

with open("data/despliegues.csv", encoding="utf-8") as f:
    filas = list(csv.DictReader(f))

fallidos = sum(1 for fila in filas if fila["causo_incidente"] == "si")
print(f"Tasa de fallas en cambios: {fallidos / len(filas):.0%}")
```
