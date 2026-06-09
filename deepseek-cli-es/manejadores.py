"""
manejadores.py - Manejadores de comandos para DeepSeek AI en español
Traducción automática: Cline Max
"""

import os
import json
import sys
from typing import Optional
from comandos import (
    Comando, Parametro, registro, ErrorArgumentoInvalido, ErrorAPI
)


# ============================================================
# Configuración de API
# ============================================================

def obtener_api_key() -> Optional[str]:
    """Obtiene la API key de DeepSeek desde variable de entorno."""
    return os.environ.get("DEEPSEEK_API_KEY")


def configurar_api_key(api_key: str) -> None:
    """Configura la API key en variable de entorno."""
    os.environ["DEEPSEEK_API_KEY"] = api_key


# ============================================================
# Manejadores de comandos
# ============================================================

def manejador_preguntar(args: list[str], args_clave: dict[str, str], contexto: dict) -> str:
    """
    Envía una pregunta a DeepSeek AI y devuelve la respuesta.
    Uso: /preguntar ¿Cuál es la capital de Francia?
    """
    if not args:
        return "❌ Error: Debes escribir una pregunta.\nEjemplo: /preguntar ¿Qué es Python?"

    pregunta = " ".join(args)
    longitud = args_clave.get("longitud", args_clave.get("l", "media"))

    if longitud not in ("corta", "media", "larga"):
        return f"❌ Error: Longitud '{longitud}' no válida. Opciones: corta, media, larga"

    api_key = obtener_api_key()
    if not api_key:
        return (
            "❌ Error: No se encontró la API key de DeepSeek.\n"
            "Configúrala con: /configurar api_key=tu_key_aquí\n"
            "O crea la variable de entorno DEEPSEEK_API_KEY"
        )

    # Mapeo de longitud a parámetros de API
    max_tokens = {"corta": 150, "media": 500, "larga": 2000}[longitud]

    try:
        import requests
        respuesta = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": pregunta}],
                "max_tokens": max_tokens
            },
            timeout=30
        )

        if respuesta.status_code == 200:
            contenido = respuesta.json()["choices"][0]["message"]["content"]
            return f"🤖 DeepSeek:\n\n{contenido}"
        elif respuesta.status_code == 401:
            return "❌ Error: API key inválida. Verifica tu clave."
        else:
            return f"❌ Error de API ({respuesta.status_code}): {respuesta.text}"

    except ImportError:
        return "❌ Error: Falta la librería 'requests'. Instálala con: pip install requests"
    except Exception as e:
        return f"❌ Error al conectar con DeepSeek: {str(e)}"


def manejador_codigo(args: list[str], args_clave: dict[str, str], contexto: dict) -> str:
    """
    Genera o explica código usando DeepSeek.
    Uso: /codigo --lenguaje python Función que calcule fibonacci
    """
    if not args:
        return "❌ Error: Debes describir qué código necesitas.\nEjemplo: /codigo --lenguaje python Función que ordene una lista"

    lenguaje = args_clave.get("lenguaje", args_clave.get("l", ""))
    descripcion = " ".join(args)

    if lenguaje:
        prompt = f"Escribe código en {lenguaje} para: {descripcion}. Proporciona solo el código con comentarios en español."
    else:
        prompt = f"Escribe código para: {descripcion}. Proporciona solo el código con comentarios en español."

    api_key = obtener_api_key()
    if not api_key:
        return (
            "❌ Error: No se encontró la API key de DeepSeek.\n"
            "Configúrala con: /configurar api_key=tu_key_aquí"
        )

    try:
        import requests
        respuesta = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000
            },
            timeout=30
        )

        if respuesta.status_code == 200:
            contenido = respuesta.json()["choices"][0]["message"]["content"]
            return f"💻 Código generado:\n\n{contenido}"
        else:
            return f"❌ Error de API ({respuesta.status_code})"

    except ImportError:
        return "❌ Error: Falta la librería 'requests'."
    except Exception as e:
        return f"❌ Error: {str(e)}"


def manejador_resumir(args: list[str], args_clave: dict[str, str], contexto: dict) -> str:
    """
    Resume un texto usando DeepSeek.
    Uso: /resumir --max-palabras 100 Texto largo a resumir...
    """
    if not args:
        return "❌ Error: Debes proporcionar texto para resumir.\nEjemplo: /resumir --max-palabras 50 [texto largo]"

    texto = " ".join(args)
    max_palabras = args_clave.get("max-palabras", args_clave.get("m", "100"))

    try:
        max_palabras_int = int(max_palabras)
    except ValueError:
        return f"❌ Error: '{max_palabras}' no es un número válido para max-palabras"

    prompt = f"Resume el siguiente texto en máximo {max_palabras_int} palabras en español:\n\n{texto}"

    api_key = obtener_api_key()
    if not api_key:
        return "❌ Error: No se encontró la API key de DeepSeek."

    try:
        import requests
        respuesta = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 500
            },
            timeout=30
        )

        if respuesta.status_code == 200:
            contenido = respuesta.json()["choices"][0]["message"]["content"]
            return f"📝 Resumen:\n\n{contenido}"
        else:
            return f"❌ Error de API ({respuesta.status_code})"

    except ImportError:
        return "❌ Error: Falta la librería 'requests'."
    except Exception as e:
        return f"❌ Error: {str(e)}"


def manejador_traducir(args: list[str], args_clave: dict[str, str], contexto: dict) -> str:
    """
    Traduce texto entre idiomas usando DeepSeek.
    Uso: /traducir --de es --a en Hola mundo
    """
    if not args:
        return "❌ Error: Debes proporcionar texto para traducir.\nEjemplo: /traducir --de es --a en Hola mundo"

    idioma_origen = args_clave.get("de", args_clave.get("d", "auto"))
    idioma_destino = args_clave.get("a", args_clave.get("para", "en"))
    texto = " ".join(args)

    prompt = f"Traduce el siguiente texto de {idioma_origen} a {idioma_destino}. Proporciona solo la traducción:\n\n{texto}"

    api_key = obtener_api_key()
    if not api_key:
        return "❌ Error: No se encontró la API key de DeepSeek."

    try:
        import requests
        respuesta = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1000
            },
            timeout=30
        )

        if respuesta.status_code == 200:
            contenido = respuesta.json()["choices"][0]["message"]["content"]
            return f"🌐 Traducción ({idioma_origen} → {idioma_destino}):\n\n{contenido}"
        else:
            return f"❌ Error de API ({respuesta.status_code})"
