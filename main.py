"""
main.py
-------
Punto de entrada del Aplicador de Homomorfismos.

Ejecutar:
    python main.py

Requisitos:
    - Python 3.9+
    - Tkinter (incluido en la instalación estándar de Python)

Autor:  Proyecto Académico – Autómatas y Lenguajes Formales
Versión: 1.0
"""

import sys


def verificar_python() -> None:
    """Verifica que la versión de Python sea 3.9 o superior."""
    if sys.version_info < (3, 9):
        print(
            "ERROR: Se requiere Python 3.9 o superior.\n"
            f"Versión actual: {sys.version}"
        )
        sys.exit(1)


def verificar_tkinter() -> None:
    """Verifica que Tkinter esté disponible en el sistema."""
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print(
            "ERROR: Tkinter no está instalado.\n"
            "En Windows, reinstala Python marcando la opción 'tcl/tk'.\n"
            "En Linux, ejecuta: sudo apt-get install python3-tk"
        )
        sys.exit(1)


def main() -> None:
    """Función principal: verifica dependencias e inicia la aplicación."""
    verificar_python()
    verificar_tkinter()

    # Importar la interfaz solo después de verificar Tkinter
    from interfaz import AplicadorApp

    app = AplicadorApp()

    # Centrar la ventana en la pantalla al inicio
    app.update_idletasks()
    ancho  = app.winfo_width()
    alto   = app.winfo_height()
    x = (app.winfo_screenwidth()  - ancho) // 2
    y = (app.winfo_screenheight() - alto)  // 2
    app.geometry(f"{ancho}x{alto}+{x}+{y}")

    app.mainloop()


if __name__ == "__main__":
    main()
