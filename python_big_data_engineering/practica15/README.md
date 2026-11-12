# Práctica 15 - OOP: Métodos y Clases

**Autor:** Metrex29

## ¿De qué va la práctica?

Práctica de programación orientada a objetos en Python del máster de Big Data e IA. Están los ejercicios básicos e intermedios de la práctica 15 y los ejemplos de teoría de las clases 18 y 19.

En esta práctica no se puede usar herencia, así que cuando una clase necesita a otra se usa composición (un objeto guarda otros objetos dentro). Todo está hecho solo con la librería estándar de Python.

## Contenido

| Carpeta | Qué hay |
|---|---|
| `ejercicios_basicos/` | Ejercicios B1 - B7 |
| `ejercicios_intermedios/` | Ejercicios I1 - I6 |
| `clase_18_clases_objetos/` | Teoría de la clase 18 y sus ejemplos |
| `clase_19_detalles_clases_objetos/` | Teoría de la clase 19 y sus ejemplos |

### Ejercicios básicos
- **B1 - Empleado:** ficha de empleado con proyectos sin repetir y salario neto mensual.
- **B2 - Pool de conexiones:** atributos de clase y `@classmethod` para controlar las conexiones abiertas.
- **B3 - Plantilla de prompt:** montar un prompt línea a línea y `__repr__`.
- **B4 - Coste de un LLM:** precios por modelo en la clase y contador de llamadas.
- **B5 - Climatizador:** atributo privado, método interno `_limitar` y name mangling.
- **B6 - Peso de envíos:** sobrecarga de `+`, `==` y `<` para sumar y ordenar paquetes.
- **B7 - Valoraciones:** `float()`, `int()`, `bool()` y `str()` con estrellas.

### Ejercicios intermedios
- **I1 - Historial de conversación:** clases `Mensaje` y `Conversacion`, recorte por tokens, `+=`, `len()` e `in`.
- **I2 - Cuotas de tokens:** cuota por equipo, peticiones rechazadas y barra de consumo.
- **I3 - Calidad de un lote:** reglas de calidad que separan registros válidos y rechazados.
- **I4 - Reservas de salas:** franjas horarias en minutos, solapes y agenda ordenada.
- **I5 - Equipos de proyecto:** corregir los 3 errores de atributos de clase y de instancia.
- **I6 - Precios en divisas:** convertir, sumar y comparar precios en EUR, USD y GBP.

### Ejemplos de teoría
Clase 18: crear objetos, `__init__` y `self`, métodos de instancia, atributos y métodos de clase, `__str__` y `__repr__`, referencias y composición.

Clase 19: convenciones de nombres y name mangling, funciones y métodos, sobrecarga de operadores, todo es un objeto, atributos dinámicos y conversión de tipos.

## Mapa del proyecto

```text
practica15/
├── README.md
├── ejercicios_basicos/
├── ejercicios_intermedios/
├── clase_18_clases_objetos/           # .md de teoría + ejemplos
└── clase_19_detalles_clases_objetos/  # .md de teoría + ejemplos
```

## Cómo ejecutarlo

1. Activar el entorno desde `python_big_data_engineering/` con `.venv\Scripts\Activate.ps1`.
2. Entrar en la carpeta del ejercicio o del ejemplo.
3. Ejecutar el archivo desde VS Code o con `python "nombre del archivo.py"`.
4. Comparar lo que sale con la salida esperada del enunciado.

Hay tres ejemplos de la clase 19 que terminan con error a propósito (`ejemplo_1_2_name_mangling`, `ejemplo_2_2_error_llamada` y `ejemplo_3_4_operadores_nativos`), porque la teoría los usa para enseñar qué pasa cuando se hace mal.

## Tecnologías

- Python 3.12.
- VS Code y PowerShell.
- Git y GitHub.
