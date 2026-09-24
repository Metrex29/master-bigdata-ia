# Practica 3: Python

Resolucion de los ejercicios de listas, funciones, paquetes, NumPy, diccionarios, pandas, control de flujo y bucles.

## Entorno

- Python 3.12
- JupyterLab
- Dependencias: `pip install -r requirements.txt`

## Estructura

- `data/`: CSV originales proporcionados con el enunciado.
- `notebooks/`: notebook resuelto.
- `src/`: funciones auxiliares.
- `outputs/`: CSV generados por el notebook.

## Ejecucion

Desde esta carpeta:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter lab notebooks/practica3_python.ipynb
```

El notebook necesita los tres CSV originales en `data/`: `ventas_retail.csv`, `empleados.csv` y `sensores_planta.csv`.
