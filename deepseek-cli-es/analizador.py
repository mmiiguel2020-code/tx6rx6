"""
analizador.py - Analizador de comandos con soporte para caracteres españoles
Traducción automática: Cline Max
"""

import unicodedata
import shlex
from typing import Optional
from comandos import registro, ErrorComandoNoEncontrado


def normalizar_texto(texto: str) -> str:
    """
    Normaliza caracteres Unicode para comparación.
    Convierte caracteres acentuados a su forma base (NFKD) y elimina marcas diacríticas.
    """
    texto_normalizado = unicodedata.normalize('NFKD', texto)
    texto_sin_marcas = ''.join(
        c for c in texto_normalizado
        if not unicodedata.combining(c)
    )
    return texto_sin_marcas


class AnalizadorComandos:
    """
    Analizador de comandos con soporte completo para español.
    Maneja acentos, ñ, caracteres especiales y normalización Unicode.
    """

    def __init__(self):
        self.prefijo = "/"

    def analizar(self, entrada: str) -> tuple[Optional[str], list[str], dict[str, str]]:
        """
        Analiza una línea de entrada y extrae el comando y sus argumentos.

        Args:
            entrada: Línea de texto ingresada por el usuario

        Returns:
            Tupla (nombre_comando, args_posicionales, args_clave)
        """
        if not entrada or not entrada.strip():
            return None, [], {}

        entrada = entrada.strip()

        # Verificar si comienza con el prefijo
        if not entrada.startswith(self.prefijo):
            return None, [], {}

        # Remover el prefijo
        resto = entrada[len(self.prefijo):].strip()

        if not resto:
            return None, [], {}

        try:
            # Dividir respetando comillas
            partes = shlex.split(resto)
        except ValueError:
            # Si hay error de parsing, dividir manualmente
            partes = resto.split()

        if not partes:
            return None, [], {}

        nombre_comando = partes[0].lower()
        args_raw = partes[1:]

        args_posicionales = []
        args_clave = {}

        i = 0
        while i < len(args_raw):
            arg = args_raw[i]

            # Argumento con nombre (--nombre o -n)
            if arg.startswith('--'):
                nombre_arg = arg[2:]
                if i + 1 < len(args_raw) and not args_raw[i + 1].startswith('-'):
                    i += 1
                    args_clave[nombre_arg] = args_raw[i]
                else:
                    args_clave[nombre_arg] = "true"
            elif arg.startswith('-') and not arg.startswith('--') and len(arg) == 2:
                abrev = arg[1]
                if i + 1 < len(args_raw) and not args_raw[i + 1].startswith('-'):
                    i += 1
                    args_clave[abrev] = args_raw[i]
                else:
                    args_clave[abrev] = "true"
            else:
                args_posicionales.append(arg)

            i += 1

        return nombre_comando, args_posicionales, args_clave

    def coincidir_comando(self, nombre: str) -> Optional[str]:
        """
        Encuentra un comando registrado que coincida con el nombre dado.
        La coincidencia es case-insensitive y soporta caracteres Unicode.

        Args:
            nombre: Nombre del comando a buscar

        Returns:
            Nombre canónico del comando o None si no se encuentra
        """
        # Intentar coincidencia exacta primero
        cmd = registro.obtener(nombre)
        if cmd:
            return cmd.nombre

        # Intentar coincidencia con normalización Unicode
        nombre_normalizado = normalizar_texto(nombre)
        for cmd_nombre in registro.nombres():
            if normalizar_texto(cmd_nombre) == nombre_normalizado:
                return cmd_nombre

        return None

    def procesar(self, entrada: str) -> tuple[Optional[str], list[str], dict[str, str]]:
        """
        Procesa una línea de entrada completa.
        Analiza y valida el comando.

        Args:
            entrada: Línea de texto ingresada por el usuario

        Returns:
            Tupla (nombre_comando, args_posicionales, args_clave)

        Raises:
            ErrorComandoNoEncontrado: Si el comando no existe
        """
        nombre_comando, args_posicionales, args_clave = self.analizar(entrada)

        if nombre_comando is None:
            return None, [], {}

        # Buscar coincidencia
        nombre_canonico = self.coincidir_comando(nombre_comando)

        if nombre_canonico is None:
            # Intentar sugerencia
            sugerencia = registro.sugerir(nombre_comando)
            raise ErrorComandoNoEncontrado(nombre_comando, sugerencia)

        return nombre_canonico, args_posicionales, args_clave


# Instancia global del analizador
analizador = AnalizadorComandos()
