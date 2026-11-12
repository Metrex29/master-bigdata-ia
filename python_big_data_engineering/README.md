# Python para Big Data Engineering

**Alumno:** Carlos Picon

Código de Python del máster de Big Data e IA. Aquí están los ejemplos de teoría de las clases 18 y 19 y la **Práctica 15 - OOP: Métodos y Clases**, todo hecho con clases y objetos y solo con la biblioteca estándar de Python.

## Preparar el entorno

Windows 11 · Python 3.12 · PowerShell

    py -3.12 -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

## Clases

| Clase | Tema | Carpeta |
|---|---|---|
| 18 | Clases y objetos | `clase_18_clases_objetos/` |
| 19 | Detalles de clases y objetos | `clase_19_detalles_clases_objetos/` |

## Contenido

| Bloque | Carpeta | Qué hay |
|---|---|---|
| Teoría clase 18 | `clase_18_clases_objetos/teoria/` | 17 ejemplos (secciones 2 - 7) |
| Teoría clase 19 | `clase_19_detalles_clases_objetos/teoria/` | 15 ejemplos (secciones 1 - 6) |
| Práctica 15 · Básicos | `clase_18_clases_objetos/ejercicios_basicos/` | B1 - B7 |
| Práctica 15 · Intermedios | `clase_18_clases_objetos/ejercicios_intermedios/` | I1 - I6 |

### Clase 18 - Clases y objetos
- **Crear objetos:** clases vacías con `pass`, `type()`, `isinstance()` y el problema de añadir atributos a mano.
- **Constructor `__init__` y `self`:** fuentes de datos, tareas de ingesta con valores por defecto y atributos calculados.
- **Métodos de instancia:** lotes de datos, ciclo de vida de una tarea y una factura con formato.
- **Atributos y métodos de clase:** sensores, reglas de calidad y el error de la cola de mensajes compartida.
- **`__str__` y `__repr__`:** productos y eventos de log.
- **Referencias y composición:** envíos y un pipeline formado por etapas.

### Clase 19 - Detalles de clases y objetos
- **Convenciones de nombres:** público, `_interno` y `__privado`, y el *name mangling*.
- **Funciones y métodos:** funciones globales, métodos de instancia y el error de llamar sin `self`.
- **Sobrecarga de operadores:** sumar y comparar resúmenes de carga, versiones de esquema, `+=`, `in` y `len()`.
- **Todo es un objeto:** tipos, referencias con objetos mutables e inmutables y atributos de objetos nativos.
- **Atributos dinámicos:** eventos de clic y convertir una línea de CSV en un objeto con `setattr` / `getattr`.
- **Conversión de tipos:** conversiones nativas y una clase de duración con `int()`, `float()`, `bool()` y `str()`.

### Práctica 15 - Nivel básico
| Ejercicio | Clase | Qué practica |
|---|---|---|
| B1 - Ficha de empleado | `Empleado` | Constructor, lista de proyectos sin duplicados y `__str__` |
| B2 - Pool de conexiones | `ConexionBD` | Atributos de clase y `@classmethod` |
| B3 - Plantilla de prompt | `PlantillaPrompt` | Construir un texto por líneas y `__repr__` |
| B4 - Coste de llamadas a un LLM | `LlamadaLLM` | Diccionario de precios de clase y contador de llamadas |
| B5 - Climatización de un CPD | `Climatizador` | Atributo privado, método interno `_limitar` y *name mangling* |
| B6 - Peso de los envíos | `PesoEnvio` | Sobrecarga de `+`, `==` y `<` para sumar y ordenar |
| B7 - Valoraciones de clientes | `Valoracion` | `float()`, `int()`, `bool()` y `str()` con estrellas |

### Práctica 15 - Nivel intermedio
| Ejercicio | Clases | Qué practica |
|---|---|---|
| I1 - Historial de conversación | `Mensaje`, `Conversacion` | Composición, `+=`, `len()`, `in` y recorte por tokens |
| I2 - Cuotas de tokens por equipo | `CuotaEquipo` | Contador de clase, `bool()`, `<` y barra de consumo |
| I3 - Control de calidad de un lote | `ReglaCalidad`, `ValidadorLote` | Validar registros y separar válidos de rechazados |
| I4 - Reservas de salas | `FranjaHoraria`, `Sala` | Horas en minutos, solapes, `in` y agenda ordenada |
| I5 - Depurar equipos de proyecto | `EquipoProyecto` | Los 3 errores de atributos de clase vs. de instancia |
| I6 - Precios en varias divisas | `Precio` | Conversión de divisas, `+`, `*`, `==`, `<` y `float()` |

> Regla de la práctica: **sin herencia ni polimorfismo**. Cuando una clase necesita a otra se usa composición (un objeto guarda otros objetos en sus atributos).

## Mapa del proyecto

```text
python_big_data_engineering/
├── README.md                      # Este archivo
├── requirements.txt               # Solo biblioteca estándar
├── .gitignore                     # .venv, __pycache__, etc.
├── .vscode/settings.json
│
├── clase_18_clases_objetos/
│   ├── README.md                  # Progreso de la clase
│   ├── clase_18_02_ejercicios_clases_objetos.md
│   ├── teoria/                    # .md de teoría + ejemplo_X_Y_....py
│   ├── ejercicios_basicos/        # Práctica 15: B1 - B7
│   └── ejercicios_intermedios/    # Práctica 15: I1 - I6
│
└── clase_19_detalles_clases_objetos/
    ├── README.md                  # Progreso de la clase
    └── teoria/                    # .md de teoría + ejemplo_X_Y_....py
```

## Cómo ejecutarlo

1. Activa el entorno: `.venv\Scripts\Activate.ps1`.
2. Entra en la carpeta del ejemplo o del ejercicio.
3. Ejecuta el archivo con ▶ en VS Code o con `python "nombre del archivo.py"`.
4. Compara lo que sale en la terminal con la **Salida esperada** del enunciado.

> Tres ejemplos de la clase 19 (`ejemplo_1_2_name_mangling`, `ejemplo_2_2_error_llamada` y `ejemplo_3_4_operadores_nativos`) terminan con un error **a propósito**: la teoría los usa para enseñar qué pasa cuando se hace mal.

## Tecnologías

- Python 3.12 (solo biblioteca estándar).
- VS Code y PowerShell.
- Git y GitHub.
- Markdown.
