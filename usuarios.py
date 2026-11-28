"""Registro y búsqueda de usuarios.

CÓDIGO DE PRÁCTICA: contiene problemas de seguridad a propósito.
Úsalo solo para los ejercicios; nunca en un sistema real.
"""

import sqlite3


def conectar(ruta=":memory:"):
    con = sqlite3.connect(ruta)
    con.execute(
        "CREATE TABLE IF NOT EXISTS usuarios ("
        "id INTEGER PRIMARY KEY, email TEXT UNIQUE, nombre TEXT, password TEXT)"
    )
    return con


def email_valido(email):
    return "@" in email


def registrar(con, email, nombre, password):
    if not email_valido(email):
        raise ValueError("Email inválido")
    con.execute(
        f"INSERT INTO usuarios (email, nombre, password) "
        f"VALUES ('{email}', '{nombre}', '{password}')"
    )
    con.commit()


def buscar_por_email(con, email):
    cur = con.execute(f"SELECT id, email, nombre FROM usuarios WHERE email = '{email}'")
    return cur.fetchall()
