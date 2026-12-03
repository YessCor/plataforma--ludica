"""Utilidades criptográficas para hash y verificación de contraseñas."""

import hashlib
import hmac
import secrets

ALGORITMO = "pbkdf2_sha256"
ITERACIONES = 600_000
BYTES_SAL = 16


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA256 con sal aleatoria de 16 bytes."""
    sal = secrets.token_hex(BYTES_SAL)
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        bytes.fromhex(sal),
        ITERACIONES,
    ).hex()
    return f"{ALGORITMO}${ITERACIONES}${sal}${derivado}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica si una contraseña coincide con el hash almacenado."""
    partes = hash_guardado.split("$")
    if len(partes) != 4:
        return False
    algoritmo, iter_texto, sal, hash_esperado = partes
    if algoritmo != ALGORITMO:
        return False
    try:
        iteraciones = int(iter_texto)
        sal_bytes = bytes.fromhex(sal)
    except ValueError:
        return False
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal_bytes,
        iteraciones,
    ).hex()
    return hmac.compare_digest(derivado, hash_esperado)
