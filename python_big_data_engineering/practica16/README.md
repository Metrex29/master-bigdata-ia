# Práctica 16 - OOP y Programación Funcional

**Alumno:** Carlos Picon

Entrega de la práctica 16 del máster de Big Data e IA. Contiene los ejemplos de teoría y los ejercicios de las clases 20 (herencia y polimorfismo) y 21 (comprehensions y programación funcional), solo con la biblioteca estándar de Python.

## Contenido

| Bloque | Carpeta | Ejercicios |
|---|---|---|
| Ejercicios clase 20 | `ejercicios_clase_20/` | Ejercicio 1, 2 y 3, P1 - P6 |
| Ejercicios clase 21 | `ejercicios_clase_21/` | P1, P2, P3 |
| Ejemplos clase 20 | `clase_20_herencia_polimorfismo/` | 13 ejemplos + 2 ejemplos resueltos |
| Ejemplos clase 21 | `clase_21_programacion_funcional/` | 9 ejemplos + 3 ejemplos resueltos |

### Clase 20 - Herencia y polimorfismo
| Ejercicio | Clases | Qué practica |
|---|---|---|
| Ejercicio 1 - Superclase Vehículo | `Vehiculo` → `Coche`, `Moto`, `Camion`, `Autobus` | Superclase con lo común y `super().__init__()` |
| P1 - Gestión de empleados | `Empleado` → `Desarrollador`, `AnalistaDatos`, `AdministradorSistemas` | Sobrescribir `mostrar_informacion()` reutilizando el de la superclase |
| P2 - Dispositivos IoT | `DispositivoIoT` → 4 sensores | Refactorizar una clase con atributos `None` a herencia, `isinstance()` y `vars()` |
| P3 - Laboratorio de Big Data | `RecursoComputacional` → `Ordenador`, `Servidor`, `DispositivoEdge` | Consumo en kWh, contar por subclase y buscar el de mayor consumo |
| Ejercicio 2 - Duck typing | Exportadores y canales de aviso | Polimorfismo **sin herencia**: basta con tener el mismo método |
| P4 - Procesamiento de archivos | `ArchivoDatos` → `ArchivoCSV`, `ArchivoJSON`, `ArchivoTXT`, `ArchivoXML` | Polimorfismo sin `super()` ni `if`, ampliar sin tocar la función |
| Ejercicio 3 - Revisar, corregir y mejorar | `Animal` → 5 animales · `SuperHeroeCombinado` | Polimorfismo con nuevos atributos y subclases; herencia múltiple cooperativa con `super()` y `**kwargs` |
| P5 - Vehículos inteligentes | `VehiculoInteligente(Vehiculo, SistemaGPS, SistemaConectividad, SistemaDiagnostico)` | Herencia múltiple, `super().__init__(**kwargs)` cooperativo y `__mro__` |
| P6 - Incidencias informáticas | `Incidencia` + `GestionPrioridad` → `TicketSoporte` → 4 tickets | Refactorizar listas paralelas e `if` anidados con herencia múltiple, `super()` y polimorfismo |

### Clase 21 - Comprehensions y programación funcional
| Ejercicio | Qué practica |
|---|---|
| P1 - Envíos logísticos | `super().calcular_coste()`, list / set / dict comprehensions, función que recibe una función y función que devuelve otra (closure) |
| P2 - Pedidos de una tienda online | `lambda`, `filter()`, `map()` y `reduce()` para filtrar, añadir el IVA y sumar |
| P3 - Ejecuciones de pipelines | Dos `filter()`, `map()`, dos `reduce()` y `sorted()` con `key=lambda` |

### Ejemplos de teoría
- **Clase 20:** herencia (`Mamifero` / `Elefante`), productos con y sin herencia, `isinstance()`, notificaciones con y sin polimorfismo, figuras con `math`, herencia múltiple, `super()` y MRO (coche y dispositivos IoT).
- **Clase 21:** list / set / dict comprehensions, funciones como valores y closures, `lambda`, funciones de orden superior, `map()`, `filter()`, `reduce()` y los 3 ejemplos resueltos (servidores, ventas y pipelines).

> Las preguntas de los enunciados (P4, P5, P6 y P1 de la clase 21) están respondidas en comentarios dentro de cada archivo.

## Mapa del proyecto

```text
practica16/
├── README.md                     # Este archivo
├── ejercicios_clase_20/
│   ├── Ejercicio 1 - Superclase Vehiculo.py
│   ├── Ejercicio P1 - Sistema de gestion de empleados.py
│   ├── Ejercicio P2 - Refactorizacion de dispositivos IoT.py
│   ├── Ejercicio P3 - Recursos de un laboratorio de Big Data.py
│   ├── Ejercicio 2 - Polimorfismo con duck typing.py
│   ├── Ejercicio P4 - Polimorfismo en procesamiento de datos.py
│   ├── Ejercicio 3 - Revisar corregir y mejorar.py
│   ├── Ejercicio P5 - Vehiculos inteligentes con herencia multiple.py
│   └── Ejercicio P6 - Refactorizacion de incidencias informaticas.py
├── ejercicios_clase_21/
│   ├── Ejercicio P1 - Analisis de envios logisticos.py
│   ├── Ejercicio P2 - Pedidos de una tienda online.py
│   └── Ejercicio P3 - Ejecuciones de pipelines de datos.py
├── clase_20_herencia_polimorfismo/   # .md de teoría + ejemplo_XX_....py
└── clase_21_programacion_funcional/  # .md de teoría + ejemplo_XX_....py
```

## Cómo ejecutarlo

1. Activa el entorno desde `python_big_data_engineering/`: `.venv\Scripts\Activate.ps1`.
2. Entra en la carpeta del ejercicio.
3. Ejecuta el archivo con ▶ en VS Code o con `python "nombre del archivo.py"`.
4. Compara lo que sale en la terminal con la **Salida esperada** o las **Comprobaciones** del enunciado.

## Tecnologías

- Python 3.12 (solo biblioteca estándar, `functools.reduce`).
- VS Code y PowerShell.
- Git y GitHub.
- Markdown.
