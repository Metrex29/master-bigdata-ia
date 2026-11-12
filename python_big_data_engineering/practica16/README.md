# Práctica 16 - OOP y Programación Funcional

**Autor:** Metrex29

## ¿De qué va la práctica?

Práctica de Python del máster de Big Data e IA dividida en dos clases:

- **Clase 20:** herencia, polimorfismo y herencia múltiple.
- **Clase 21:** comprehensions y programación funcional (`lambda`, `map()`, `filter()` y `reduce()`).

Están los ejercicios de las dos clases y los ejemplos de teoría pasados a archivos `.py`. Todo está hecho solo con la librería estándar de Python.

## Contenido

| Carpeta | Qué hay |
|---|---|
| `ejercicios_clase_20/` | Ejercicios 1, 2 y 3 y ejercicios propuestos P1 - P6 |
| `ejercicios_clase_21/` | Ejercicios propuestos P1 - P3 |
| `clase_20_herencia_polimorfismo/` | Teoría de la clase 20 y sus ejemplos |
| `clase_21_programacion_funcional/` | Teoría de la clase 21 y sus ejemplos |

### Ejercicios clase 20
- **Ejercicio 1 - Vehículos:** superclase `Vehiculo` y subclases `Coche`, `Moto`, `Camion` y `Autobus`.
- **Ejercicio 2 - Duck typing:** dos ejemplos de polimorfismo sin herencia (exportar un informe y avisos de un pipeline).
- **Ejercicio 3 - Revisar y mejorar:** el ejemplo de los animales y el de los superhéroes, corregidos y con atributos y clases nuevas.
- **P1 - Empleados:** `Empleado` con desarrolladores, analistas de datos y administradores de sistemas.
- **P2 - Dispositivos IoT:** pasar una clase con muchos atributos a `None` a una superclase con cuatro sensores.
- **P3 - Laboratorio de Big Data:** ordenadores, servidores y dispositivos Edge con su consumo en kWh.
- **P4 - Procesar archivos:** CSV, JSON, TXT y XML con polimorfismo, sin `super()` ni `if`.
- **P5 - Vehículos inteligentes:** herencia múltiple de cuatro clases con `super()` y `**kwargs`, y el MRO.
- **P6 - Incidencias:** refactorizar un programa con listas paralelas e ifs anidados usando herencia múltiple y polimorfismo.

### Ejercicios clase 21
- **P1 - Envíos logísticos:** costes con herencia y `super()`, comprehensions y funciones que reciben o devuelven funciones.
- **P2 - Pedidos de una tienda:** pedidos completados, IVA y facturación total con `filter()`, `map()` y `reduce()`.
- **P3 - Pipelines de datos:** ejecuciones correctas, lentas, totales y orden por duración con `sorted()`.

### Ejemplos de teoría
Clase 20: herencia con `Mamifero` y `Elefante`, productos con y sin herencia, `isinstance()`, notificaciones con y sin polimorfismo, figuras, instrumentos, herencia múltiple, `super()` y MRO.

Clase 21: comprehensions de listas, conjuntos y diccionarios, funciones como valores, closures, `lambda`, `map()`, `filter()`, `reduce()` y los tres ejemplos resueltos (servidores, ventas y pipelines).

## Mapa del proyecto

```text
practica16/
├── README.md
├── ejercicios_clase_20/
├── ejercicios_clase_21/
├── clase_20_herencia_polimorfismo/   # .md de teoría + ejemplos
└── clase_21_programacion_funcional/  # .md de teoría + ejemplos
```

## Cómo ejecutarlo

1. Activar el entorno desde `python_big_data_engineering/` con `.venv\Scripts\Activate.ps1`.
2. Entrar en la carpeta del ejercicio o del ejemplo.
3. Ejecutar el archivo desde VS Code o con `python "nombre del archivo.py"`.
4. Comparar lo que sale con la salida esperada o las comprobaciones del enunciado.

Las preguntas de los enunciados (P4, P5, P6 de la clase 20 y P1 de la clase 21) están respondidas en comentarios dentro de cada archivo.

## Tecnologías

- Python 3.12.
- VS Code y PowerShell.
- Git y GitHub.
