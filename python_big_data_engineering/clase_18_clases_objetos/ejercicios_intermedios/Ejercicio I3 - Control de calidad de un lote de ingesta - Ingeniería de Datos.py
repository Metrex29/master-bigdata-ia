"""Ejercicio I3 - Control de calidad de un lote de ingesta - Ingeniería de Datos
Dos clases relacionadas por composición: ValidadorLote guarda objetos
ReglaCalidad y separa los registros válidos de los rechazados."""

class ReglaCalidad:
    def __init__(self, columna, tipo, obligatoria=True, minimo=None):
        self.columna = columna
        self.tipo = tipo
        self.obligatoria = obligatoria
        self.minimo = minimo
    def comprobar(self, registro):
        valor = registro.get(self.columna)
        # 1. falta la columna o vale None
        if valor is None:
            if self.obligatoria == True:
                return f"{self.columna}: falta"
            else:
                return None
        # 2. tipo incorrecto
        if type(valor).__name__ != self.tipo:
            return f"{self.columna}: se esperaba {self.tipo}"
        # 3. menor que el minimo
        if self.minimo is not None and valor < self.minimo:
            return f"{self.columna}: menor que {self.minimo}"
        return None
    def __repr__(self):
        texto = f"Regla({self.columna}:{self.tipo}"
        if self.minimo is not None:
            texto += f">={self.minimo}"
        if self.obligatoria == False:
            texto += "?"
        return texto + ")"

class ValidadorLote:
    def __init__(self, nombre):
        self.nombre = nombre
        self.__reglas = []
        self.validos = []
        self.rechazados = []
    def __iadd__(self, regla):
        self.__reglas.append(regla)
        return self
    def __len__(self):
        return len(self.__reglas)
    def validar(self, registro):
        errores = []
        for regla in self.__reglas:
            error = regla.comprobar(registro)
            if error is not None:
                errores.append(error)
        return errores
    def procesar(self, lote):
        self.validos = []
        self.rechazados = []
        for registro in lote:
            errores = self.validar(registro)
            if errores:
                self.rechazados.append((registro, errores))
            else:
                self.validos.append(registro)
    def tasa_calidad(self):
        total = len(self.validos) + len(self.rechazados)
        if total == 0:
            return 0.0
        return round(len(self.validos) / total * 100, 1)
    def __str__(self):
        lineas = []
        lineas.append(f"Validador {self.nombre} · {len(self)} reglas")
        lineas.append(f"Válidos: {len(self.validos)} | Rechazados: {len(self.rechazados)} | Calidad: {self.tasa_calidad()} %")
        for registro, errores in self.rechazados:
            lineas.append(f"  - {registro['id_pedido']}: {'; '.join(errores)}")
        return "\n".join(lineas)

validador = ValidadorLote("pedidos_silver")
validador += ReglaCalidad("id_pedido", "int")
validador += ReglaCalidad("cliente", "str")
validador += ReglaCalidad("importe", "float", minimo=0.01)
validador += ReglaCalidad("unidades", "int", minimo=1)
validador += ReglaCalidad("cupon", "str", obligatoria=False)

lote = [
    {"id_pedido": 5001, "cliente": "C-17", "importe": 89.9, "unidades": 2},
    {"id_pedido": 5002, "cliente": "C-03", "importe": "45,00", "unidades": 1},
    {"id_pedido": 5003, "importe": 12.5, "unidades": 0, "cupon": "BF26"},
    {"id_pedido": 5004, "cliente": "C-17", "importe": 230.0, "unidades": 4, "cupon": "BF26"},
    {"id_pedido": 5005, "cliente": "C-88", "importe": -5.0, "unidades": 1, "cupon": 10},
]
validador.procesar(lote)
print(validador)
print([r["id_pedido"] for r in validador.validos])
print(ReglaCalidad("importe", "float", minimo=0.01), ReglaCalidad("cupon", "str", obligatoria=False))
