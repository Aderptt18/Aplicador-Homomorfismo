"""
utils.py
--------
Utilidades del Aplicador de Homomorfismos.

Contiene funciones auxiliares independientes de la interfaz gráfica:
  - Exportación de resultados a TXT.
  - Formateo de textos de proceso.
  - Validaciones de entradas del usuario.
  - Gestión del historial de sesión.

Autor:  Proyecto Académico – Autómatas y Lenguajes Formales
Versión: 1.0
"""

from __future__ import annotations

import os
from datetime import datetime


# ======================================================================
# Formateo de resultados
# ======================================================================

def formatear_pasos(pasos: list[tuple[str, str]]) -> str:
    """
    Convierte la lista de pasos en una cadena legible.

    Parámetros:
        pasos (list): Lista de tuplas (símbolo, imagen).

    Retorna:
        str: Texto con cada transformación en una línea.

    Ejemplo:
        [('a', '01'), ('b', '10')] → "a → 01\nb → 10"
    """
    if not pasos:
        return "(sin pasos)"
    return "\n".join(f"  {s}  →  {img}" for s, img in pasos)


def formatear_reglas(reglas: dict[str, str]) -> str:
    """
    Formatea el diccionario de reglas para mostrarlo en pantalla.

    Parámetros:
        reglas (dict): Mapa símbolo → imagen.

    Retorna:
        str: Texto con cada regla en una línea.
    """
    if not reglas:
        return "(sin reglas definidas)"
    return "\n".join(f"  h({s}) = {v}" for s, v in sorted(reglas.items()))


def formatear_resultado_completo(
    cadena: str,
    reglas: dict[str, str],
    resultado: dict,
) -> str:
    """
    Genera el bloque de texto completo que se muestra en el área de resultados.

    Parámetros:
        cadena   (str):  Cadena de entrada del usuario.
        reglas   (dict): Reglas del homomorfismo.
        resultado (dict): Diccionario devuelto por Homomorfismo.aplicar().

    Retorna:
        str: Bloque formateado con cabecera, proceso y resultado.
    """
    separador = "─" * 45
    lineas = [
        separador,
        f"  Cadena original : {cadena}",
        f"  Alfabeto fuente : {', '.join(sorted(reglas.keys()))}",
        "",
        "  Reglas del homomorfismo:",
        formatear_reglas(reglas),
        "",
        "  Proceso paso a paso:",
    ]

    if resultado["exito"]:
        lineas.append(formatear_pasos(resultado["pasos"]))
        lineas += [
            "",
            f"  Resultado final : {resultado['resultado']}",
        ]
    else:
        if resultado["pasos"]:
            lineas.append(formatear_pasos(resultado["pasos"]))
        lineas += [
            "",
            f"  ⚠ {resultado['mensaje']}",
        ]

    lineas.append(separador)
    return "\n".join(lineas)


# ======================================================================
# Exportación a TXT
# ======================================================================

def exportar_a_txt(
    contenido: str,
    ruta_archivo: str,
) -> str:
    """
    Exporta el contenido dado a un archivo de texto.

    Parámetros:
        contenido     (str): Texto a guardar.
        ruta_archivo  (str): Ruta completa del archivo destino.

    Retorna:
        str: Mensaje de confirmación con la ruta usada.

    Lanza:
        OSError: Si no se puede escribir el archivo.
    """
    encabezado = (
        "=" * 50 + "\n"
        "  APLICADOR DE HOMOMORFISMOS\n"
        "  Autómatas y Lenguajes Formales\n"
        f"  Exportado el: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        "=" * 50 + "\n\n"
    )

    with open(ruta_archivo, "w", encoding="utf-8") as f:
        f.write(encabezado)
        f.write(contenido)

    return f"Archivo guardado en:\n{ruta_archivo}"


def generar_nombre_exportacion(directorio: str = ".") -> str:
    """
    Genera un nombre de archivo único con marca de tiempo.

    Parámetros:
        directorio (str): Carpeta donde se guardará el archivo.

    Retorna:
        str: Ruta completa sugerida para el archivo de exportación.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre = f"homomorfismo_{timestamp}.txt"
    return os.path.join(directorio, nombre)


# ======================================================================
# Gestión del historial
# ======================================================================

def crear_entrada_historial(
    cadena: str,
    reglas: dict[str, str],
    resultado: dict,
) -> dict:
    """
    Crea un registro de historial para una transformación realizada.

    Parámetros:
        cadena    (str):  Cadena de entrada.
        reglas    (dict): Reglas aplicadas.
        resultado (dict): Resultado de la aplicación.

    Retorna:
        dict con claves: 'timestamp', 'cadena', 'reglas',
                          'resultado', 'exito'.
    """
    return {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "cadena": cadena,
        "reglas": dict(reglas),           # copia defensiva
        "resultado": resultado.get("resultado", ""),
        "exito": resultado.get("exito", False),
    }


def formatear_entrada_historial(entrada: dict) -> str:
    """
    Formatea una entrada del historial para mostrarla en la lista.

    Parámetros:
        entrada (dict): Registro creado por crear_entrada_historial().

    Retorna:
        str: Texto de una sola línea apto para un Listbox.
    """
    estado = "✓" if entrada["exito"] else "✗"
    reglas_cortas = ", ".join(
        f"h({s})={v}" for s, v in sorted(entrada["reglas"].items())
    )
    return (
        f"[{entrada['timestamp']}] {estado} "
        f"'{entrada['cadena']}' → '{entrada['resultado']}'  |  {reglas_cortas}"
    )


# ======================================================================
# Validaciones de entrada
# ======================================================================

def validar_simbolo(simbolo: str) -> str | None:
    """
    Valida que un símbolo sea exactamente 1 carácter no vacío.

    Parámetros:
        simbolo (str): Texto ingresado por el usuario.

    Retorna:
        str:  Mensaje de error (o None si la validación es correcta).
    """
    s = simbolo.strip()
    if not s:
        return "El símbolo no puede estar vacío."
    if len(s) != 1:
        return f"El símbolo debe ser exactamente 1 carácter (recibido: '{s}')."
    return None


def validar_imagen(imagen: str) -> str | None:
    """
    Valida que la imagen del homomorfismo no esté vacía.

    Nota: La imagen puede ser la cadena vacía (homomorfismo con ε),
          pero el usuario debe indicarlo explícitamente dejando el campo
          vacío a propósito; por eso esta función solo advierte.

    Parámetros:
        imagen (str): Texto ingresado por el usuario.

    Retorna:
        str:  Mensaje de advertencia (o None si es aceptable).
    """
    # Permitimos imagen vacía (homomorfismo borrador)
    return None


def validar_cadena_entrada(cadena: str) -> str | None:
    """
    Valida que la cadena de entrada no esté vacía.

    Parámetros:
        cadena (str): Cadena introducida por el usuario.

    Retorna:
        str:  Mensaje de error (o None si es válida).
    """
    if not cadena.strip():
        return "La cadena de entrada no puede estar vacía."
    return None
