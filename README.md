# ∑ Aplicador de Homomorfismos

> Proyecto académico para la materia **Autómatas y Lenguajes Formales**

---

## Índice

1. [Descripción](#descripción)
2. [Instalación y ejecución](#instalación-y-ejecución)
3. [Estructura del proyecto](#estructura-del-proyecto)
4. [Concepto teórico](#concepto-teórico)
5. [Explicación del funcionamiento](#explicación-del-funcionamiento)
6. [Pseudocódigo](#pseudocódigo)
7. [Diagrama de flujo](#diagrama-de-flujo)
8. [Ejemplo de uso](#ejemplo-de-uso)
9. [Funcionalidades](#funcionalidades)

---

## Descripción

**Aplicador de Homomorfismos** es una herramienta educativa de escritorio que permite:

- Definir las reglas de un homomorfismo `h: Σ* → Δ*`.
- Ingresar una cadena sobre el alfabeto fuente `Σ`.
- Ver el resultado paso a paso y el resultado final.
- Consultar el historial de transformaciones.
- Exportar los resultados a un archivo `.txt`.

---

## Instalación y ejecución

### Requisitos

| Requisito | Versión mínima |
|-----------|---------------|
| Python    | 3.9           |
| Tkinter   | incluido en Python estándar |

### Pasos

```bash
# 1. Clona o descarga el repositorio
git clone https://github.com/tu-usuario/Aplicador-Homomorfismo.git
cd Aplicador-Homomorfismo

# 2. Ejecuta el programa (no se necesita instalar nada extra)
python main.py
```

> **Windows**: Doble clic en `main.py` también funciona si Python está asociado a archivos `.py`.

---

## Estructura del proyecto

```
Aplicador-Homomorfismo/
│
├── main.py          # Punto de entrada; verifica dependencias e inicia la app
├── interfaz.py      # Interfaz gráfica completa (Tkinter)
├── homomorfismo.py  # Lógica de negocio: clase Homomorfismo
├── utils.py         # Utilidades: formateo, exportación, historial, validaciones
└── README.md        # Esta documentación
```

### Responsabilidades de cada módulo

| Módulo | Responsabilidad |
|--------|----------------|
| `main.py` | Verificar Python ≥ 3.9, verificar Tkinter, centrar ventana, iniciar `mainloop` |
| `homomorfismo.py` | Almacenar reglas, aplicar h(w) símbolo a símbolo, detectar símbolos inválidos |
| `interfaz.py` | Construir la UI, capturar eventos, coordinar `Homomorfismo` y `utils` |
| `utils.py` | Formatear texto de resultados, exportar TXT, gestionar historial, validar entradas |

---

## Concepto teórico

Un **homomorfismo** sobre cadenas es una función:

```
h : Σ → Δ*
```

que se extiende a palabras de forma que:

```
h(ε)        = ε                 (cadena vacía → cadena vacía)
h(xa)       = h(x) · h(a)      (concatenación)
```

Dicho de otro modo: para aplicar `h` a una cadena `w = a₁a₂...aₙ` se
reemplaza cada símbolo `aᵢ` por su imagen `h(aᵢ)` y se concatenan los
resultados:

```
h(w) = h(a₁) · h(a₂) · ... · h(aₙ)
```

### Ejemplo clásico

```
Alfabeto: Σ = {a, b}

Reglas:
  h(a) = 01
  h(b) = 10

Cadena de entrada:  w = abba

Aplicación:
  h(a) = 01
  h(b) = 10
  h(b) = 10
  h(a) = 01

Resultado: h(abba) = 01 · 10 · 10 · 01 = 01101001
```

---

## Explicación del funcionamiento

### Flujo de datos

```
Usuario
  │
  ├─[1]─ Define reglas: h(a)=01, h(b)=10
  │        └─ Se almacenan en un dict Python: {'a':'01','b':'10'}
  │
  ├─[2]─ Ingresa cadena: "abba"
  │
  ├─[3]─ Presiona "Aplicar Homomorfismo"
  │
  └─[4]─ El programa:
           1. Valida que la cadena no esté vacía.
           2. Valida que existan reglas cargadas.
           3. Recorre 'a', 'b', 'b', 'a' uno por uno.
           4. Por cada símbolo busca su imagen en el dict.
           5. Acumula los pasos y construye el resultado.
           6. Muestra el proceso y el resultado en pantalla.
           7. Guarda la transformación en el historial.
```

### Lógica central (`homomorfismo.py`)

```python
resultado = []
pasos     = []

for simbolo in cadena:          # recorrer símbolo a símbolo
    if simbolo in self.reglas:
        imagen = self.reglas[simbolo]
        pasos.append((simbolo, imagen))
        resultado.append(imagen)
    else:
        invalidos.append(simbolo)   # error: sin regla

cadena_resultado = "".join(resultado)   # concatenar todo
```

---

## Pseudocódigo

```
PROGRAMA AplicadorHomomorfismos

  INICIO
    MOSTRAR ventana principal

    REPETIR
      LEER símbolo, imagen  (para cada regla)
      SI símbolo es exactamente 1 carácter ENTONCES
        GUARDAR reglas[símbolo] ← imagen
      FIN SI

    AL PRESIONAR "Aplicar Homomorfismo"
      LEER cadena

      SI cadena está vacía ENTONCES
        MOSTRAR error "Cadena vacía"
        TERMINAR acción
      FIN SI

      SI reglas está vacío ENTONCES
        MOSTRAR error "Sin reglas cargadas"
        TERMINAR acción
      FIN SI

      pasos    ← lista vacía
      invalidos← lista vacía
      resultado← lista vacía

      PARA CADA símbolo EN cadena HACER
        SI símbolo EXISTE EN reglas ENTONCES
          imagen ← reglas[símbolo]
          AGREGAR (símbolo, imagen) A pasos
          AGREGAR imagen A resultado
        SINO
          AGREGAR símbolo A invalidos
        FIN SI
      FIN PARA

      SI invalidos NO está vacío ENTONCES
        MOSTRAR error con los símbolos inválidos
      SINO
        cadena_resultado ← UNIR(resultado)
        MOSTRAR pasos uno a uno
        MOSTRAR cadena_resultado
        GUARDAR en historial
      FIN SI

  FIN
```

---

## Diagrama de flujo

```
┌─────────────────────────┐
│      INICIO             │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  Definir reglas h(x)    │
│  Símbolo → Imagen       │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  ¿Reglas válidas?       │──── NO ──► Mostrar error
└───────────┬─────────────┘
            │ SÍ
            ▼
┌─────────────────────────┐
│  Ingresar cadena w      │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  ¿Cadena no vacía?      │──── NO ──► Mostrar error
└───────────┬─────────────┘
            │ SÍ
            ▼
┌─────────────────────────┐
│  i ← 0                  │
│  resultado ← ""          │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  i < longitud(cadena)?  │──── NO ──► Mostrar resultado
└───────────┬─────────────┘
            │ SÍ
            ▼
┌─────────────────────────┐
│  s ← cadena[i]          │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  ¿s tiene regla?        │──── NO ──► Marcar símbolo inválido
└───────────┬─────────────┘
            │ SÍ
            ▼
┌─────────────────────────┐
│  resultado += h(s)      │
│  Registrar paso          │
│  i ← i + 1              │
└───────────┬─────────────┘
            │
            └──────────────► (volver a verificar i < longitud)

                ▼ (al terminar el bucle)
┌─────────────────────────┐
│  ¿Hay inválidos?        │──── SÍ ──► Mostrar error de símbolos
└───────────┬─────────────┘
            │ NO
            ▼
┌─────────────────────────┐
│  Mostrar proceso        │
│  Mostrar resultado final│
│  Guardar en historial   │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│         FIN             │
└─────────────────────────┘
```

---

## Ejemplo de uso

### 1. Definir el homomorfismo

En el panel **"Definir Homomorfismo h(x)"**:

| Símbolo | h(x) |
|---------|------|
| `a`     | `01` |
| `b`     | `10` |

Presiona **"Guardar reglas"**.

### 2. Ingresar la cadena

Escribe `abba` en el campo de cadena.

### 3. Aplicar

Presiona **"▶ Aplicar Homomorfismo"**.

### Salida esperada

```
─────────────────────────────────────────────
  Cadena original : abba
  Alfabeto fuente : a, b

  Reglas del homomorfismo:
    h(a) = 01
    h(b) = 10

  Proceso paso a paso:
    a  →  01
    b  →  10
    b  →  10
    a  →  01

  Resultado final : 01101001
─────────────────────────────────────────────
```

---

## Funcionalidades

| # | Funcionalidad | Estado |
|---|--------------|--------|
| 1 | Ingresar símbolos del alfabeto | ✅ |
| 2 | Definir reglas del homomorfismo | ✅ |
| 3 | Ingresar cadena de entrada | ✅ |
| 4 | Aplicar homomorfismo automáticamente | ✅ |
| 5 | Mostrar resultado final | ✅ |
| 6 | Validar símbolos sin regla | ✅ |
| 7 | Mensajes de error claros | ✅ |
| 8 | Historial de transformaciones | ✅ |
| 9 | Botón limpiar | ✅ |
| 10 | Validación de entradas vacías | ✅ |
| 11 | Paso a paso de la transformación | ✅ |
| 12 | Exportar resultados a TXT | ✅ |
| 13 | Diseño visual con colores | ✅ |
| 14 | Manejo de excepciones | ✅ |

---

*Proyecto desarrollado con Python 3 estándar + Tkinter. Sin dependencias externas.*