"""
homomorfismo.py
---------------
Módulo de lógica central para el Aplicador de Homomorfismos.

Un homomorfismo h: Σ* → Δ* es una función que extiende
un mapeo de símbolos a palabras, tal que para toda cadena
w = a1a2...an se tiene:
    h(w) = h(a1) · h(a2) · ... · h(an)

Autor:  Proyecto Académico – Autómatas y Lenguajes Formales
Versión: 1.0
"""


class Homomorfismo:
    """
    Representa un homomorfismo sobre un alfabeto dado.

    Atributos:
        reglas (dict): Diccionario que mapea cada símbolo del
                       alfabeto fuente a su imagen en el alfabeto destino.
                       Ej.: {'a': '01', 'b': '10'}
    """

    def __init__(self):
        """Inicializa el homomorfismo con un diccionario vacío de reglas."""
        self.reglas: dict[str, str] = {}

    # ------------------------------------------------------------------
    # Configuración de reglas
    # ------------------------------------------------------------------

    def agregar_regla(self, simbolo: str, imagen: str) -> None:
        """
        Agrega o actualiza la regla h(símbolo) = imagen.

        Parámetros:
            simbolo (str): Símbolo del alfabeto fuente (debe ser exactamente 1 carácter).
            imagen  (str): Cadena del alfabeto destino asignada al símbolo.

        Lanza:
            ValueError: Si el símbolo no es exactamente 1 carácter.
        """
        if len(simbolo) != 1:
            raise ValueError(
                f"El símbolo '{simbolo}' debe ser exactamente 1 carácter."
            )
        self.reglas[simbolo] = imagen

    def limpiar_reglas(self) -> None:
        """Elimina todas las reglas almacenadas."""
        self.reglas.clear()

    def tiene_regla(self, simbolo: str) -> bool:
        """
        Comprueba si existe una regla para el símbolo dado.

        Parámetros:
            simbolo (str): Carácter a verificar.

        Retorna:
            bool: True si existe la regla, False en caso contrario.
        """
        return simbolo in self.reglas

    # ------------------------------------------------------------------
    # Aplicación del homomorfismo
    # ------------------------------------------------------------------

    def aplicar(self, cadena: str) -> dict:
        """
        Aplica el homomorfismo a la cadena de entrada.

        Recorre la cadena símbolo a símbolo, reemplazando cada uno
        con su imagen según las reglas definidas y construyendo el
        resultado final por concatenación.

        Parámetros:
            cadena (str): Cadena de entrada sobre el alfabeto fuente.

        Retorna:
            dict con las claves:
                'exito'      (bool)  – True si la aplicación fue exitosa.
                'resultado'  (str)   – Cadena resultado (vacía si hubo error).
                'pasos'      (list)  – Lista de tuplas (símbolo, imagen).
                'invalidos'  (list)  – Símbolos sin regla definida.
                'mensaje'    (str)   – Descripción del resultado o error.

        Lanza:
            ValueError: Si la cadena está vacía.
        """
        if not cadena:
            raise ValueError("La cadena de entrada no puede estar vacía.")

        pasos: list[tuple[str, str]] = []
        invalidos: list[str] = []
        resultado: list[str] = []

        # Recorrer la cadena símbolo a símbolo
        for simbolo in cadena:
            if self.tiene_regla(simbolo):
                imagen = self.reglas[simbolo]
                pasos.append((simbolo, imagen))
                resultado.append(imagen)
            else:
                # Símbolo no definido en el homomorfismo
                if simbolo not in invalidos:
                    invalidos.append(simbolo)

        if invalidos:
            return {
                "exito": False,
                "resultado": "",
                "pasos": pasos,
                "invalidos": invalidos,
                "mensaje": (
                    f"Error: Los símbolos {invalidos} no tienen "
                    "regla definida en el homomorfismo."
                ),
            }

        cadena_resultado = "".join(resultado)
        return {
            "exito": True,
            "resultado": cadena_resultado,
            "pasos": pasos,
            "invalidos": [],
            "mensaje": f"Homomorfismo aplicado correctamente. Resultado: {cadena_resultado}",
        }

    # ------------------------------------------------------------------
    # Validaciones auxiliares
    # ------------------------------------------------------------------

    def validar_cadena(self, cadena: str) -> list[str]:
        """
        Retorna la lista de símbolos de la cadena que NO tienen regla.

        Parámetros:
            cadena (str): Cadena a validar.

        Retorna:
            list[str]: Símbolos sin regla (puede estar vacía).
        """
        return [s for s in cadena if not self.tiene_regla(s)]

    def obtener_alfabeto(self) -> list[str]:
        """
        Retorna los símbolos del alfabeto fuente (con regla definida).

        Retorna:
            list[str]: Lista ordenada de símbolos.
        """
        return sorted(self.reglas.keys())

    def __repr__(self) -> str:
        reglas_str = ", ".join(
            f"h({s})={v}" for s, v in sorted(self.reglas.items())
        )
        return f"Homomorfismo({{{reglas_str}}})"
