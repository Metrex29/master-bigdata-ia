"""Genera el proyecto Power BI (PBIP: TMDL + PBIR) del dashboard de NébulaPlay a partir de los CSV."""
import csv
import json
import re
import shutil
import sys
import uuid
from pathlib import Path

CSV_DIR = Path(sys.argv[1])          # C:\cursos\spark-cluster\datos\nebulaplay\powerbi
OUT = Path(sys.argv[2])              # ...\practica26\powerbi
THEMES = Path(r"C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\sharedresources\BaseThemes")
NOMBRE = "Dashboard_NebulaPlay"
TABLAS = ["kpi_mensual", "kpi_pais_plan", "engagement", "ranking_contenidos", "bajas_detalle",
          "cohortes_retencion", "soporte", "riesgo_churn"]
NO_SUMAR = {"ranking_global", "ranking_en_tipo", "meses_desde_alta", "percentil_riesgo", "edad"}

if OUT.exists():
    shutil.rmtree(OUT)
SM = OUT / f"{NOMBRE}.SemanticModel"
RP = OUT / f"{NOMBRE}.Report"


def w(path, contenido):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(contenido, str):
        contenido = json.dumps(contenido, ensure_ascii=False, indent=2)
    path.write_text(contenido, encoding="utf-8")


def tipo(valores):
    v = [x for x in valores if x != ""]
    if not v:
        return "string"
    if all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", x) for x in v):
        return "dateTime"
    if all(re.fullmatch(r"-?\d+", x) for x in v):
        return "int64"
    if all(re.fullmatch(r"-?\d+(\.\d+)?([eE]-?\d+)?", x) for x in v):
        return "double"
    if all(x in ("True", "False", "true", "false") for x in v):
        return "boolean"
    return "string"


M_TIPO = {"dateTime": "type date", "int64": "Int64.Type", "double": "type number",
          "string": "type text", "boolean": "type logical"}

MEDIDAS = {
    "kpi_mensual": [
        ("MRR último mes", "VAR ultimo = MAX ( kpi_mensual[mes] )\nRETURN CALCULATE ( SUM ( kpi_mensual[mrr_eur] ), kpi_mensual[mes] = ultimo )", "#,0.00 €"),
        ("Clientes activos", "VAR ultimo = MAX ( kpi_mensual[mes] )\nRETURN CALCULATE ( SUM ( kpi_mensual[activos_fin] ), kpi_mensual[mes] = ultimo )", "#,0"),
        ("MRR vs año anterior %", "VAR ultimo = MAX ( kpi_mensual[mes] )\nVAR actual = CALCULATE ( SUM ( kpi_mensual[mrr_eur] ), kpi_mensual[mes] = ultimo )\nVAR anterior = CALCULATE ( SUM ( kpi_mensual[mrr_eur] ), kpi_mensual[mes] = EDATE ( ultimo, -12 ) )\nRETURN DIVIDE ( actual - anterior, anterior )", "0.0%"),
        ("Churn medio %", "AVERAGE ( kpi_mensual[tasa_churn_pct] ) / 100", "0.00%"),
    ],
    "kpi_pais_plan": [
        ("ARPU", "DIVIDE ( SUM ( kpi_pais_plan[mrr_eur] ), SUM ( kpi_pais_plan[clientes_pagadores] ) )", "#,0.00 €"),
    ],
    "riesgo_churn": [
        ("Clientes en riesgo alto", 'CALCULATE ( COUNTROWS ( riesgo_churn ), riesgo_churn[segmento_riesgo] = "Alto" )', "#,0"),
        ("MRR en riesgo alto", 'CALCULATE ( SUM ( riesgo_churn[importe_medio_eur_90d] ), riesgo_churn[segmento_riesgo] = "Alto" )', "#,0.00 €"),
    ],
}

# ---------------- Modelo semántico (TMDL) ----------------
w(SM / "definition.pbism", {"version": "4.0", "settings": {}})
w(SM / ".platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                     "metadata": {"type": "SemanticModel", "displayName": NOMBRE},
                     "config": {"version": "2.0", "logicalId": str(uuid.uuid4())}})
w(SM / "definition" / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
ruta = str(CSV_DIR).rstrip("\\") + "\\"
w(SM / "definition" / "expressions.tmdl",
  f'expression RutaCSV = "{ruta}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
  "\tqueryGroup: Parametros\n\n\tannotation PBI_ResultType = Text\n")
model = ["model Model", "\tculture: es-ES", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
         "\tsourceQueryCulture: es-ES", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
         "queryGroup Parametros", "", "annotation __PBI_TimeIntelligenceEnabled = 0", ""]
model += [f"ref table {t}" for t in TABLAS]
w(SM / "definition" / "model.tmdl", "\n".join(model) + "\n")

esquemas = {}
for t in TABLAS:
    with open(CSV_DIR / f"{t}.csv", encoding="utf-8-sig", newline="") as f:
        filas = list(csv.reader(f))
    cab, datos = filas[0], filas[1:]
    tipos = {c: tipo([r[i] for r in datos]) for i, c in enumerate(cab)}
    esquemas[t] = tipos
    L = [f"table {t}", ""]
    for nombre, expr, fmt in MEDIDAS.get(t, []):
        L += [f"\tmeasure '{nombre}' = ```", *[f"\t\t\t{x}" for x in expr.split("\n")], "\t\t\t```",
              f"\t\tformatString: {fmt}", ""]
    for c, ty in tipos.items():
        L += [f"\tcolumn {c}", f"\t\tdataType: {ty}"]
        if ty == "dateTime":
            L.append("\t\tformatString: dd/mm/yyyy")
        elif ty == "double":
            L.append("\t\tformatString: #,0.00")
        elif ty == "int64":
            L.append("\t\tformatString: 0")
        suma = ty in ("int64", "double") and c not in NO_SUMAR
        L += [f"\t\tsummarizeBy: {'sum' if suma else 'none'}", f"\t\tsourceColumn: {c}", ""]
    cambios = ", ".join(f'{{"{c}", {M_TIPO[ty]}}}' for c, ty in tipos.items())
    L += [f"\tpartition {t} = m", "\t\tmode: import", "\t\tsource = ```", "\t\t\t\tlet",
          f'\t\t\t\t    Origen = Csv.Document(File.Contents(RutaCSV & "{t}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
          "\t\t\t\t    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),",
          f'\t\t\t\t    Tipos = Table.TransformColumnTypes(Encabezados, {{{cambios}}}, "en-US")',
          "\t\t\t\tin", "\t\t\t\t    Tipos", "\t\t\t\t```", ""]
    w(SM / "definition" / "tables" / f"{t}.tmdl", "\n".join(L))

# ---------------- Informe (PBIR) ----------------
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report"
w(RP / "definition.pbir", {"$schema": f"{SCH}/definitionProperties/2.0.0/schema.json", "version": "4.0",
                           "datasetReference": {"byPath": {"path": f"../{NOMBRE}.SemanticModel"}}})
w(RP / ".platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                     "metadata": {"type": "Report", "displayName": NOMBRE},
                     "config": {"version": "2.0", "logicalId": str(uuid.uuid4())}})
tema = "CY24SU10" if (THEMES / "CY24SU10.json").exists() else sorted(THEMES.glob("CY*.json"))[-1].stem
dest_tema = RP / "StaticResources" / "SharedResources" / "BaseThemes"
dest_tema.mkdir(parents=True, exist_ok=True)
shutil.copy(THEMES / f"{tema}.json", dest_tema / f"{tema}.json")
D = RP / "definition"
w(D / "version.json", {"$schema": f"{SCH}/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(D / "report.json", {"$schema": f"{SCH}/definition/report/1.0.0/schema.json",
                      "layoutOptimization": "None",
                      "themeCollection": {"baseTheme": {"name": tema, "reportVersionAtImport": "5.55",
                                                        "type": "SharedResources"}},
                      "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                                            "items": [{"name": tema, "path": f"BaseThemes/{tema}.json", "type": "BaseTheme"}]}],
                      "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True}})


# --- ayudas para campos ---
def col(t, c):
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}


def med(t, m):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": m}}


AGG = {"sum": 0, "avg": 1, "count": 5}
AGG_TXT = {"sum": "Sum", "avg": "Avg", "count": "CountNonNull"}


def proj(t, campo, agg=None, medida=False):
    if medida:
        return {"field": med(t, campo), "queryRef": f"{t}.{campo}", "nativeQueryRef": campo}
    if agg:
        return {"field": {"Aggregation": {"Expression": col(t, campo), "Function": AGG[agg]}},
                "queryRef": f"{AGG_TXT[agg]}({t}.{campo})", "nativeQueryRef": f"{AGG_TXT[agg]} of {campo}"}
    return {"field": col(t, campo), "queryRef": f"{t}.{campo}", "nativeQueryRef": campo, "active": True}


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


paginas = []


def pagina(nombre, titulo, visuales):
    paginas.append(nombre)
    P = D / "pages" / nombre
    w(P / "page.json", {"$schema": f"{SCH}/definition/page/1.0.0/schema.json", "name": nombre,
                        "displayName": titulo, "displayOption": "FitToPage", "height": 720, "width": 1280})
    for z, (vid, tipo_v, pos, roles, extra) in enumerate(visuales):
        x, y, ancho, alto = pos
        visual = {"visualType": tipo_v, "drillFilterOtherVisuals": True}
        if roles:
            visual["query"] = {"queryState": {r: {"projections": p} for r, p in roles.items()}}
        if extra.get("sort"):
            visual["query"]["sortDefinition"] = {"sort": [{"field": extra["sort"][0], "direction": extra["sort"][1]}],
                                                 "isDefaultSort": False}
        if extra.get("objects"):
            visual["objects"] = extra["objects"]
        if tipo_v == "card":
            visual.setdefault("objects", {})["categoryLabels"] = [{"properties": {"show": lit("false")}}]
        if extra.get("titulo"):
            visual["visualContainerObjects"] = {"title": [{"properties": {
                "show": lit("true"), "text": lit("'" + extra["titulo"].replace("'", "''") + "'")}}]}
        cont = {"$schema": f"{SCH}/definition/visualContainer/1.0.0/schema.json", "name": vid,
                "position": {"x": x, "y": y, "z": z * 1000, "width": ancho, "height": alto, "tabOrder": z * 1000},
                "visual": visual}
        if extra.get("filtros"):
            cont["filterConfig"] = {"filters": extra["filtros"]}
        w(P / "visuals" / vid / "visual.json", cont)


def filtro_in(t, c, valor_literal):
    return {"name": f"f_{t}_{c}", "field": col(t, c), "type": "Categorical",
            "filter": {"Version": 2, "From": [{"Name": "a", "Entity": t, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "a"}}, "Property": c}}],
                           "Values": [[{"Literal": {"Value": valor_literal}}]]}}}]}}


def filtro_top(t, c, por, n):
    return {"name": f"top_{t}_{c}", "field": col(t, c), "type": "TopN",
            "filter": {"Version": 2, "From": [
                {"Name": "subquery", "Expression": {"Subquery": {"Query": {
                    "Version": 2, "From": [{"Name": "r", "Entity": t, "Type": 0}],
                    "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "r"}}, "Property": c}, "Name": "field"}],
                    "OrderBy": [{"Direction": 2, "Expression": {"Aggregation": {"Expression": {"Column": {
                        "Expression": {"SourceRef": {"Source": "r"}}, "Property": por}}, "Function": 0}}}],
                    "Top": n}}}, "Type": 2},
                {"Name": "r", "Entity": t, "Type": 0}],
                "Where": [{"Condition": {"In": {
                    "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "r"}}, "Property": c}}],
                    "Table": {"SourceRef": {"Source": "subquery"}}}}}]}}


def textbox(texto):
    return {"objects": {"general": [{"properties": {"paragraphs": [
        {"textRuns": [{"value": linea}]} for linea in texto.split("\n")]}}]}}


K, PP, B = "kpi_mensual", "kpi_pais_plan", "bajas_detalle"
pagina("negocio", "Negocio", [
    ("card_mrr", "card", (0, 0, 310, 110), {"Values": [proj(K, "MRR último mes", medida=True)]}, {"titulo": "MRR último mes"}),
    ("card_clientes", "card", (323, 0, 310, 110), {"Values": [proj(K, "Clientes activos", medida=True)]}, {"titulo": "Clientes activos"}),
    ("card_yoy", "card", (646, 0, 310, 110), {"Values": [proj(K, "MRR vs año anterior %", medida=True)]}, {"titulo": "MRR vs año anterior"}),
    ("card_churn", "card", (970, 0, 310, 110), {"Values": [proj(K, "Churn medio %", medida=True)]}, {"titulo": "Churn medio"}),
    ("combo_altas_bajas", "lineClusteredColumnComboChart", (0, 120, 635, 290),
     {"Category": [proj(K, "mes")], "Y": [proj(K, "altas", "sum"), proj(K, "bajas", "sum")],
      "Y2": [proj(K, "tasa_churn_pct", "sum")]},
     {"titulo": "Altas, bajas y churn mensual",
      "objects": {"labels": [{"properties": {"show": lit("true")},
                              "selector": {"metadata": f"Sum({K}.tasa_churn_pct)"}}]}}),
    ("area_mrr_pais", "stackedAreaChart", (645, 120, 635, 290),
     {"Category": [proj(PP, "mes")], "Y": [proj(PP, "mrr_eur", "sum")], "Series": [proj(PP, "pais")]},
     {"titulo": "MRR por país (EUR)"}),
    ("linea_arpu", "lineChart", (0, 420, 450, 300),
     {"Category": [proj(PP, "mes")], "Y": [proj(PP, "ARPU", medida=True)], "Series": [proj(PP, "plan")]},
     {"titulo": "ARPU por plan"}),
    ("anillo_motivos", "donutChart", (460, 420, 400, 300),
     {"Category": [proj(B, "motivo_baja")], "Y": [proj(B, "bajas", "sum")]},
     {"titulo": "¿Por qué se van?"}),
    ("segm_plan", "slicer", (870, 420, 410, 140), {"Values": [proj(PP, "plan")]}, {"titulo": "Plan"}),
    ("nota_eventos", "textbox", (870, 570, 410, 150), None,
     textbox("Oct 2025: estreno de «El último Faro», las altas pasan de 494 a 1.262.\n"
             "Mar 2026: subida de precio del plan Estándar, el churn pasa del 4,3 % al 6,0 % (6,3 % en abril).")),
])

R, E, C, S = "ranking_contenidos", "engagement", "cohortes_retencion", "soporte"
avg_ret = {"Aggregation": {"Expression": col(C, "pct_retencion"), "Function": 1}}
pagina("contenido", "Contenido y soporte", [
    ("barras_top10", "clusteredBarChart", (0, 0, 635, 350),
     {"Category": [proj(R, "titulo")], "Y": [proj(R, "horas", "sum")], "Series": [proj(R, "origen")]},
     {"titulo": "Top 10 contenidos", "filtros": [filtro_top(R, "titulo", "horas", 10)],
      "sort": ({"Aggregation": {"Expression": col(R, "horas"), "Function": 0}}, "Descending")}),
    ("barras_100_tipo", "hundredPercentStackedBarChart", (645, 0, 635, 350),
     {"Category": [proj(E, "tipo")], "Y": [proj(E, "horas", "sum")], "Series": [proj(E, "dispositivo")]},
     {"titulo": "Horas por tipo de contenido y dispositivo"}),
    ("matriz_cohortes", "pivotTable", (0, 360, 760, 360),
     {"Rows": [proj(C, "cohorte")], "Columns": [proj(C, "meses_desde_alta")], "Values": [proj(C, "pct_retencion", "avg")]},
     {"titulo": "Retención por cohorte (%)",
      "objects": {"values": [{"properties": {"backColor": {"solid": {"color": {"expr": {"FillRule": {
          "Input": avg_ret,
          "FillRule": {"linearGradient2": {
              "min": {"color": {"Literal": {"Value": "'#F8696B'"}}},
              "max": {"color": {"Literal": {"Value": "'#63BE7B'"}}},
              "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'noColor'"}}}}}}}}}}},
          "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"Avg({C}.pct_retencion)"}}]}}),
    ("linea_satisfaccion", "lineChart", (770, 360, 510, 240),
     {"Category": [proj(S, "mes")], "Y": [proj(S, "satisfaccion_media", "avg")], "Series": [proj(S, "categoria")]},
     {"titulo": "Satisfacción media de soporte por categoría"}),
    ("card_top1", "card", (770, 610, 510, 110), {"Values": [proj(R, "horas", "sum")]},
     {"titulo": "Horas vistas del contenido nº 1", "filtros": [filtro_in(R, "ranking_global", "1L")]}),
])

RC = "riesgo_churn"
pagina("riesgo", "Riesgo de baja", [
    ("card_riesgo_alto", "card", (0, 0, 300, 110), {"Values": [proj(RC, "Clientes en riesgo alto", medida=True)]},
     {"titulo": "Clientes en riesgo alto"}),
    ("card_mrr_riesgo", "card", (310, 0, 300, 110), {"Values": [proj(RC, "MRR en riesgo alto", medida=True)]},
     {"titulo": "MRR en riesgo alto (al mes)"}),
    ("columnas_pais", "columnChart", (0, 120, 610, 300),
     {"Category": [proj(RC, "pais")], "Y": [proj(RC, "cliente_id", "count")], "Series": [proj(RC, "segmento_riesgo")]},
     {"titulo": "Clientes por país y segmento de riesgo"}),
    ("barras_plan", "clusteredBarChart", (620, 0, 660, 200),
     {"Category": [proj(RC, "plan_actual")], "Y": [proj(RC, "prob_baja", "avg")]},
     {"titulo": "Probabilidad media de baja por plan"}),
    ("dispersion", "scatterChart", (620, 210, 660, 210),
     {"Category": [proj(RC, "cliente_id")], "Series": [proj(RC, "segmento_riesgo")],
      "X": [proj(RC, "horas_30d", "sum")], "Y": [proj(RC, "prob_baja", "sum")]},
     {"titulo": "Horas vistas en 30 días frente a probabilidad de baja"}),
    ("tabla_llamadas", "tableEx", (0, 430, 1280, 290),
     {"Values": [proj(RC, c) for c in ["cliente_id", "pais", "plan_actual", "dias_desde_ultima_sesion",
                                         "pagos_fallidos_90d", "prob_baja"]]},
     {"titulo": "Lista de llamadas del equipo de retención",
      "filtros": [filtro_in(RC, "segmento_riesgo", "'Alto'")],
      "sort": (col(RC, "prob_baja"), "Descending")}),
])

w(D / "pages" / "pages.json", {"$schema": f"{SCH}/definition/pagesMetadata/1.0.0/schema.json",
                               "pageOrder": paginas, "activePageName": paginas[0]})
w(OUT / f"{NOMBRE}.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
                           "version": "1.0", "artifacts": [{"report": {"path": f"{NOMBRE}.Report"}}],
                           "settings": {"enableAutoRecovery": True}})
print("Proyecto generado en", OUT, "· tema", tema)
for t, ty in esquemas.items():
    print(t, ty)
