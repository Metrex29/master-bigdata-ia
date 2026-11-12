# Python para Big Data Engineering

**Alumno:** Carlos Picon

Código de Python del máster de Big Data e IA. Todas las clases comparten un único entorno virtual, `requirements.txt` y `.gitignore`.

## Preparar el entorno

Windows 11 · Python 3.12 · PowerShell

    py -3.12 -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

## Prácticas

| Práctica | Clases | Carpeta |
|---|---|---|
| 15 - OOP: Métodos y Clases | 18 · Clases y objetos<br>19 · Detalles de clases y objetos | [`practica15/`](practica15/) |
| 16 - OOP y Programación Funcional | 20 · Herencia y polimorfismo<br>21 · Programación funcional | [`practica16/`](practica16/) |

## Mapa del proyecto

```text
python_big_data_engineering/
├── README.md              # Este archivo
├── requirements.txt       # Solo biblioteca estándar
├── .gitignore             # .venv, __pycache__, etc.
├── .vscode/settings.json
├── practica15/            # Clases 18 y 19 + ejercicios de la práctica 15
└── practica16/            # Clases 20 y 21 + ejercicios de la práctica 16
```
