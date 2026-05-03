"""
comandos.py - Sistema de registro y manejo de comandos en español para DeepSeek AI
Traducción automática: Cline Max
"""

from dataclasses import dataclass, field
from typing import Callable, Optional
import re


@dataclass
class Parametro:
    """Define un parámetro para un comando."""
    nombre: str
    abreviatura: str = ""
    tipo: type = str
    descripcion: str = ""
    predeterminado: Optional[str] = None
    opciones: list[str] = field(default_factory=list)
    requerido: bool = False


@dataclass
class Comando:
    """Define un comando con nombre en español y alias en inglés."""
    nombre: str
    alias: str = ""
    descripcion: str = ""
    manejador: Optional[Callable] = None
    parametros: list[Parametro] = field(default_factory=list)
    ejemplos: list[str] = field(default_factory=list)

    @property
    def texto_ayuda(self) -> str:
        """Genera texto de ayuda detallado en español."""
        lineas = []
        lineas.append(f"╔═══ {self.nombre.upper()} ═══╗")
        lineas.append(f"")
        lineas.append(f"  {self.descripcion}")
        if self.alias:
            lineas.append(f"  Alias: /{self.alias}")
        lineas.append(f"")
        lineas.append(f"  Uso: /{self.nombre} [opciones]")
        lineas.append(f"")

        if self.parametros:
            lineas.append(f"  Parámetros:")
            for p in self.parametros:
                tipo_str = {
                    str: "texto",
                    int: "número",
                    bool: "sí/no"
                }.get(p.tipo, "texto")

                pred = f" (predeterminado: {p.predeterminado})" if p.predeterminado else ""
                req = " (requerido)" if p.requerido else ""
                abrev = f", -{p.abreviatura}" if p.abreviatura else ""

                if p.opciones:
                    lineas.append(f"    --{p.nombre}{abrev}: {p.descripcion}")
                    lineas.append(f"      Tipo: {tipo_str}{req}{pred}")
                    lineas.append(f"      Opciones: {', '.join(p.opciones)}")
                else:
                    lineas.append(f"    --{p.nombre}{abrev}: {p.descripcion}")
                    lineas.append(f"      Tipo: {tipo_str}{req}{pred}")
                lineas.append(f"")

        if self.ejemplos:
            lineas.append(f"  Ejemplos:")
            for ej in self.ejemplos:
                lineas.append(f"    /{self.nombre} {ej}")
            lineas.append(f"")

        return "\n".join(lineas)


class ErrorComandoNoEncontrado(Exception):
    """Excepción cuando no se encuentra un comando."""
    def __init__(self, nombre: str, sugerencia: str = ""):
        self.nombre = nombre
        self.sugerencia = sugerencia
        mensaje = f"Comando '/{nombre}' no encontrado."
        if sugerencia:
            mensaje += f" ¿Quiso decir '/{sugerencia}'?"
        super().__init__(mensaje)


class ErrorArgumentoInvalido(Exception):
    """Excepción para argumentos inválidos."""
    pass


class ErrorAPI(Exception):
    """Excepción para errores de API de DeepSeek."""
    pass


class RegistroComandos:
    """Registro central de comandos disponibles."""

    def __init__(self):
        self._comandos: dict[str, Comando] = {}
        self._alias_map: dict[str, str] = {}

    def registrar(self, comando: Comando) -> None:
        """Registra un comando en el sistema."""
        self._comandos[comando.nombre] = comando
        if comando.alias:
            self._alias_map[comando.alias] = comando.nombre

    def obtener(self, nombre: str) -> Optional[Comando]:
        """Obtiene un comando por nombre o alias."""
        if nombre in self._comandos:
            return self._comandos[nombre]
        if nombre in self._alias_map:
            return self._comandos[self._alias_map[nombre]]
        return None

    def listar(self) -> list[Comando]:
        """Lista todos los comandos registrados."""
        return list(self._comandos.values())

    def nombres(self) -> list[str]:
        """Lista todos los nombres de comandos (incluyendo alias)."""
        resultado = list(self._comandos.keys())
        resultado.extend(self._alias_map.keys())
        return resultado

    def distancia_levenshtein(self, s1: str, s2: str) -> int:
        """Calcula distancia Levenshtein entre dos cadenas."""
        if len(s1) < len(s2):
            return self.distancia_levenshtein(s2, s1)

        if len(s2) == 0:
            return len(s1)

        fila_anterior = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            fila_actual = [i + 1]
            for j, c2 in enumerate(s2):
                inserciones = fila_anterior[j + 1] + 1
                eliminaciones = fila_actual[j] + 1
                sustituciones = fila_anterior[j] + (c1 != c2)
                fila_actual.append(min(inserciones, eliminaciones, sustituciones))
            fila_anterior = fila_actual

        return fila_anterior[len(s2)]

    def sugerir(self, nombre: str, max_distancia: int = 3) -> Optional[str]:
        """Sugiere un comando similar usando distancia Levenshtein."""
        mejor_distancia = float('inf')
        mejor_comando = None

        for cmd_nombre in self.nombres():
            dist = self.distancia_levenshtein(nombre.lower(), cmd_nombre.lower())
            if dist < mejor_distancia and dist <= max_distancia:
                mejor_distancia = dist
                mejor_comando = cmd_nombre

        return mejor_comando


# Instancia global del registro
registro = RegistroComandos()
