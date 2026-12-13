"""Página de huevos + panel de precios. Un solo archivo, sin base de datos.

Los precios se guardan en datos.json. Usuario fijo: admin. La contraseña está en clave.txt (no se sube a GitHub).
"""
import hmac
import json
import os
import time

from flask import Flask, jsonify, request, send_from_directory

BASE = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(BASE, "datos.json")
CLAVE = os.path.join(BASE, "clave.txt")
USUARIO = "admin"  # el usuario es fijo; la contraseña está solo en clave.txt (no se sube a GitHub)

app = Flask(__name__)


def leer_precios():
    try:
        with open(DATOS, encoding="utf-8") as f:
            d = json.load(f)
        return {"bandeja": int(d.get("bandeja", 0)), "media": int(d.get("media", 0))}
    except Exception:
        return {"bandeja": 0, "media": 0}


def clave_correcta(usuario, intento):
    if not hmac.compare_digest(usuario.encode(), USUARIO.encode()):
        return False
    try:
        with open(CLAVE, encoding="utf-8") as f:
            real = f.read().strip()
    except FileNotFoundError:
        return False
    return bool(real) and hmac.compare_digest(intento.encode(), real.encode())


@app.get("/")
def inicio():
    return send_from_directory(BASE, "index.html")


@app.get("/admin")
def admin():
    return send_from_directory(BASE, "admin.html")


@app.get("/api/precios")
def ver_precios():
    r = jsonify(leer_precios())
    r.headers["Cache-Control"] = "no-store"
    return r


@app.post("/api/precios")
def cambiar_precios():
    if not clave_correcta(request.headers.get("X-Usuario", ""), request.headers.get("X-Clave", "")):
        time.sleep(1)  # frena a quien pruebe claves al azar
        return jsonify(error="clave incorrecta"), 401
    datos = request.get_json(silent=True) or {}
    if datos.get("verificar"):
        return jsonify(ok=True)
    try:
        nuevos = {"bandeja": int(datos["bandeja"]), "media": int(datos["media"])}
        if min(nuevos.values()) < 0:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        return jsonify(error="precios inválidos"), 400
    tmp = DATOS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(nuevos, f)
    os.replace(tmp, DATOS)
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
