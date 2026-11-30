"""Genera presentation/dp750-project.pptx (python presentation/generar_pptx.py). Necesita python-pptx y Pillow."""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent
CAP = RAIZ / "capturas"

OSCURO = RGBColor(0x1B, 0x24, 0x30)   # fondo de portada y cierre
TINTA = RGBColor(0x1F, 0x29, 0x37)    # texto principal
GRIS = RGBColor(0x5B, 0x67, 0x75)     # texto secundario
SUAVE = RGBColor(0xEE, 0xF1, 0xF5)    # fondo de tarjetas
LAVA = RGBColor(0xE8, 0x4A, 0x2F)     # acento (rojo Databricks)
VERDE = RGBColor(0x2E, 0x8B, 0x57)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
TITULO = "Cambria"
CUERPO = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def texto(slide, x, y, w, h, contenido, size=16, color=TINTA, bold=False, font=CUERPO, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, nombre=None):
    """contenido: str o lista de (texto, {opciones}) por párrafo."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if nombre:
        tb.name = nombre
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    parrafos = contenido if isinstance(contenido, list) else [(contenido, {})]
    for i, (t, o) in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = o.get("align", align)
        p.space_after = Pt(o.get("after", 6))
        r = p.add_run()
        r.text = t
        f = r.font
        f.size = Pt(o.get("size", size))
        f.bold = o.get("bold", bold)
        f.italic = o.get("italic", False)
        f.name = o.get("font", font)
        f.color.rgb = o.get("color", color)
    return tb


def tarjeta(slide, x, y, w, h, color=SUAVE, nombre=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.06
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    s.shadow.inherit = False
    if nombre:
        s.name = nombre
    return s


def circulo(slide, x, y, d, etiqueta, color=LAVA, size=16):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = color
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = etiqueta
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = CUERPO
    r.font.color.rgb = BLANCO
    return c


def imagen(slide, ruta, x, y, w, h, alt):
    """Encaja la imagen en la caja manteniendo proporción, centrada."""
    iw, ih = Image.open(ruta).size
    escala = min(w / iw, h / ih)
    rw, rh = iw * escala, ih * escala
    pic = slide.shapes.add_picture(str(ruta), Inches(x + (w - rw) / 2), Inches(y + (h - rh) / 2), Inches(rw), Inches(rh))
    pic.name = alt[:60]
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def titulo(slide, t, sub=None):
    texto(slide, 0.6, 0.45, 12.1, 0.75, t, size=36, bold=True, font=TITULO, nombre="Título")
    if sub:
        texto(slide, 0.6, 1.2, 12.1, 0.45, sub, size=16, color=GRIS, nombre="Subtítulo")


def numero(slide, n):
    texto(slide, 12.2, 7.0, 0.6, 0.3, f"{n} / 8", size=10, color=GRIS, align=PP_ALIGN.RIGHT, nombre="Número")


def fondo(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


# 1 · Título y objetivo ------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, OSCURO)
texto(s, 0.8, 1.0, 11.5, 0.5, "PROYECTO FINAL DP-750 · AZURE DATABRICKS", size=14, color=LAVA, bold=True)
texto(s, 0.8, 1.55, 11.5, 1.6, "Pedidos, clientes y envíos: un pipeline incremental que se valida solo",
      size=40, color=BLANCO, bold=True, font=TITULO)
texto(s, 0.8, 3.35, 11.0, 0.9,
      "Cargar cada día los ficheros de una tienda online, apartar lo que viene mal, guardar el historial "
      "y publicar datos fiables para informes, todo reproducible desde Git.", size=18, color=RGBColor(0xC9, 0xD1, 0xDB))
for i, (num, lab) in enumerate([("7,5 M", "pedidos procesados"), ("3", "cargas: buena, incremental y rota"),
                                ("8", "bloques DP-750 (A–H)")]):
    x = 0.8 + i * 3.9
    texto(s, x, 4.75, 3.6, 0.9, num, size=54, color=LAVA, bold=True, font=TITULO)
    texto(s, x, 5.7, 3.6, 0.5, lab, size=16, color=BLANCO)
texto(s, 0.8, 6.75, 11.5, 0.4, "Carlos Raúl Picón · Máster IA y Big Data · Tajamar · noviembre 2026", size=12,
      color=RGBColor(0x9A, 0xA5, 0xB1))
s.notes_slide.notes_text_frame.text = (
    "Presento un pipeline de ingeniería de datos en Azure Databricks. El objetivo no es solo mover datos, "
    "sino demostrar que el resultado es correcto: con una carga normal, con una incremental y con una rota.")

# 2 · Problema ---------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, BLANCO)
titulo(s, "El problema: ficheros sucios que cambian",
       "Tres fuentes, tres formatos y ninguna se puede sobrescribir sin perder información")
fuentes = [
    ("CSV", "Clientes", "750.150 filas", ["Nombres e ids nulos", "Segmentos inventados", "Cambian de dirección: hay que guardar el historial"]),
    ("PQ", "Pedidos", "6,8 M + 670 mil filas", ["Importes negativos y fechas nulas", "Duplicados dentro y entre cargas", "Cambian de estado (O → F)"]),
    ("JSON", "Envíos", "1,1 M + 668 mil filas", ["Entrega anterior al envío", "Sin transportista", "Envíos de pedidos que no existen"]),
]
for i, (ico, nombre, vol, problemas) in enumerate(fuentes):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 2.0, 3.8, 3.3, nombre=f"Tarjeta {nombre}")
    circulo(s, x + 0.35, 2.35, 0.9, ico, size=14 if len(ico) > 2 else 16)
    texto(s, x + 1.45, 2.45, 2.2, 0.45, nombre, size=22, bold=True, font=TITULO)
    texto(s, x + 1.45, 2.92, 2.2, 0.35, vol, size=13, color=GRIS)
    texto(s, x + 0.35, 3.65, 3.2, 1.6, [(f"– {p}", {"after": 8}) for p in problemas], size=16)
texto(s, 0.6, 5.85, 12.1, 0.5,
      "Y un día llega un fichero con columnas cambiadas: el pipeline no puede romperse ni dejar pasar esos datos.",
      size=15, color=LAVA, bold=True)
numero(s, 2)
s.notes_slide.notes_text_frame.text = (
    "Datos sintéticos a partir de TPC-H, con errores metidos a propósito y de forma reproducible. "
    "La carga 3 cambia el esquema de clientes para probar qué pasa con una entrada incorrecta.")

# 3 · Arquitectura -----------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, BLANCO)
titulo(s, "Arquitectura de la solución")
imagen(s, RAIZ / "docs" / "arquitectura.png", 0.6, 1.35, 12.1, 5.5,
       "Diagrama: origen y volumen landing, bronze con Auto Loader, silver con reglas y MERGE, gold con modelo y marts, orquestado por un Lakeflow Job")
numero(s, 3)
s.notes_slide.notes_text_frame.text = (
    "Todo en serverless y en Unity Catalog. El job tiene 7 tareas: tests, ingesta, tres tareas de silver, gold y validación. "
    "Se despliega con un Asset Bundle.")

# 4 · Fuentes, tablas y procesamiento ------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, BLANCO)
titulo(s, "Fuentes, tablas y procesamiento en Databricks")
imagen(s, CAP / "02_arbol_objetos.png", 0.6, 1.45, 2.9, 5.6, "Árbol del catálogo proyecto_dp750_carlos con bronze, gold y silver")
capas = [
    (LAVA, "Bronze", "Auto Loader (availableNow) lee solo ficheros nuevos. Añade _archivo, _carga y _fecha_ingesta; lo desconocido va a _rescued_data."),
    (GRIS, "Silver", "Reglas de calidad, deduplicación y MERGE: clientes SCD2 con hash, pedidos y envíos SCD1. Rechazos con motivo y métricas por carga."),
    (RGBColor(0xC9, 0xA2, 0x27), "Gold", "dim_cliente, dim_fecha y fact_pedidos, más tres data marts: ventas mensuales, rendimiento de envíos y top clientes."),
]
for i, (col, nom, desc) in enumerate(capas):
    y = 1.5 + i * 1.85
    tarjeta(s, 3.9, y, 8.8, 1.6, nombre=f"Capa {nom}")
    circulo(s, 4.2, y + 0.4, 0.8, nom[0], color=col, size=20)
    texto(s, 5.3, y + 0.22, 7.2, 0.4, nom, size=20, bold=True, font=TITULO)
    texto(s, 5.3, y + 0.67, 7.2, 0.85, desc, size=14)
numero(s, 4)
s.notes_slide.notes_text_frame.text = (
    "Catálogo propio con sufijo porque el metastore es compartido. Tablas gestionadas. "
    "Gold se recalcula entero: el historial ya está en silver.")

# 5 · Funcionalidades DP-750 -------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, BLANCO)
titulo(s, "Funcionalidades DP-750 implementadas", "Los ocho bloques del enunciado, con su evidencia en el repositorio")
bloques = [
    ("A", "Entorno y UC", "Catálogo, esquemas, volumen, serverless"),
    ("B", "Seguridad", "Grants, máscara, filtro de fila, tags, linaje"),
    ("C", "Ingesta", "Auto Loader CSV, Parquet y JSON"),
    ("D", "Delta e incremental", "MERGE SCD1/SCD2, historial, time travel"),
    ("E", "Calidad", "Reglas, rechazos con motivo, umbral"),
    ("F", "Orquestación", "Job de 7 tareas, programación, reintentos"),
    ("G", "Optimización", "Liquid clustering + OPTIMIZE medido"),
    ("H", "SDLC", "Asset Bundle, pytest dentro del job, Git"),
]
for i, (letra, nom, desc) in enumerate(bloques):
    fila, col = divmod(i, 4)
    x, y = 0.6 + col * 3.05, 2.0 + fila * 2.45
    tarjeta(s, x, y, 2.8, 2.15, nombre=f"Bloque {letra}")
    circulo(s, x + 0.3, y + 0.3, 0.7, letra, size=20)
    texto(s, x + 1.15, y + 0.4, 1.55, 0.6, nom, size=16, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    texto(s, x + 0.3, y + 1.2, 2.3, 0.85, desc, size=14, color=GRIS)
numero(s, 5)
s.notes_slide.notes_text_frame.text = "Nivel 3 del enunciado: orquestación, monitorización, seguridad, tests y optimización demostrada."

# 6 · Demostración -----------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, BLANCO)
titulo(s, "Demostración: datos buenos y datos rotos")
for i, (img, alt, cab, col, desc) in enumerate([
    ("job_ok.png", "Ejecución de la carga 1: las 7 tareas en verde", "Carga 1 · 3 min 32 s · todo en verde", VERDE,
     "6,8 M pedidos validados; 11 de 11 comprobaciones OK al final del job."),
    ("job_fallo.png", "Ejecución de la carga 3: falla la tarea de validación", "Carga 3 · la validación para el job", LAVA,
     "500 de 500 clientes y 1.000 de 1.000 pedidos rechazados. Las columnas nuevas quedan en _rescued_data y nada llega a gold."),
]):
    y = 1.55 + i * 2.75
    tarjeta(s, 0.6, y, 12.1, 2.45, nombre=f"Ejecución {i + 1}")
    imagen(s, RAIZ / "presentation" / img, 0.85, y + 0.25, 8.3, 1.95, alt)
    texto(s, 9.45, y + 0.3, 3.05, 1.9, [(cab, {"bold": True, "size": 16, "color": col}), (desc, {"size": 14})])
numero(s, 6)
s.notes_slide.notes_text_frame.text = (
    "En directo: databricks bundle run pipeline_pedidos --params carga=carga_2. "
    "Si no hay conexión, se enseñan estas ejecuciones y el historial del job.")

# 7 · Resultados y validaciones ------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, BLANCO)
titulo(s, "Resultados y validaciones")
stats = [("668.079", "pedidos nuevos en la carga 2"), ("2.000", "pedidos actualizados, 500 repetidos ignorados"),
         ("5.000", "versiones históricas de clientes (SCD2)")]
for i, (n, l) in enumerate(stats):
    y = 1.5 + i * 1.3
    texto(s, 0.6, y, 2.9, 0.75, n, size=40, bold=True, color=LAVA, font=TITULO)
    texto(s, 3.55, y + 0.15, 2.7, 0.75, l, size=14, color=GRIS, anchor=MSO_ANCHOR.MIDDLE)
tarjeta(s, 0.6, 5.5, 5.65, 1.4, nombre="Seguridad")
texto(s, 0.85, 5.62, 5.2, 1.2, [("Seguridad comprobada", {"bold": True, "size": 16}),
                                ("Fuera de los grupos: teléfono ***-***-2988 y solo EUROPE (50 filas). Dentro: teléfono completo y 5 regiones (250 filas).", {"size": 14})])
datos = CategoryChartData()
datos.categories = ["Antes (400 ficheros)", "Después (CLUSTER BY + OPTIMIZE)"]
datos.add_series("MB leídos", (812, 10.8))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(6.75), Inches(1.45), Inches(5.95), Inches(4.0), datos)
ch = gf.chart
ch.has_title = True
ch.chart_title.text_frame.text = "Optimización: MB leídos por la consulta de un mes"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
ch.has_legend = False
pl = ch.plots[0]
pl.gap_width = 60
pl.has_data_labels = True
pl.data_labels.font.size = Pt(14)
pl.data_labels.number_format = '0.0 "MB"'
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.series[0].format.fill.solid()
pl.series[0].format.fill.fore_color.rgb = LAVA
ch.value_axis.visible = False
ch.value_axis.has_major_gridlines = False
ch.value_axis.maximum_scale = 1000
ch.category_axis.tick_labels.font.size = Pt(12)
ch.category_axis.reverse_order = True
texto(s, 6.75, 5.6, 5.95, 1.3, [("Ficheros leídos: 400 → 1 (94 % podados). Tiempo: 1,62 s → 0,74 s.", {"size": 14}),
                                ("Mismo resultado; no se ejecuta VACUUM para conservar el historial.", {"size": 14, "color": GRIS})])
numero(s, 7)
s.notes_slide.notes_text_frame.text = (
    "La segunda carga solo inserta y actualiza lo que cambia; la validación cuadra bronze, silver y gold. "
    "La optimización baja un 98 % los bytes leídos; el tiempo mejora menos porque la consulta ya era corta.")

# 8 · Conclusiones y mejoras --------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
fondo(s, OSCURO)
texto(s, 0.6, 0.45, 12.1, 0.75, "Conclusiones y mejoras", size=36, bold=True, color=BLANCO, font=TITULO, nombre="Título")
izq = ["Medirlo todo vale más que mover datos: métricas por carga, motivo de cada rechazo y una validación final.",
       "Auto Loader en modo rescue y las reglas evitan que un cambio de esquema rompa o ensucie el pipeline.",
       "Serverless y el bundle hacen el proyecto reproducible sin clúster, dentro de la cuota de Azure for Students."]
der = ["Pasar silver a Lakeflow Declarative Pipelines con expectations y APPLY CHANGES para el SCD2.",
       "Probar los permisos con una segunda identidad y grupos de cuenta.",
       "Disparar el job por llegada de ficheros en vez de a las 6:00."]
for x, cab, items in [(0.6, "Lo aprendido", izq), (6.85, "Siguientes pasos", der)]:
    texto(s, x, 1.6, 5.9, 0.5, cab, size=22, bold=True, color=LAVA, font=TITULO)
    for i, it in enumerate(items):
        y = 2.35 + i * 1.45
        circulo(s, x, y + 0.05, 0.5, str(i + 1), size=14)
        texto(s, x + 0.75, y, 5.1, 1.3, it, size=16, color=BLANCO)
texto(s, 0.6, 6.8, 12.1, 0.4, "Código, capturas e informe: master-bigdata-ia/proyecto-dp750", size=12,
      color=RGBColor(0x9A, 0xA5, 0xB1))
s.notes_slide.notes_text_frame.text = "Cierre: lo que funciona, lo que costó y lo siguiente que haría."

salida = RAIZ / "presentation" / "dp750-project.pptx"
prs.save(salida)
print(salida)
