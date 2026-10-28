import os
import json
from urllib.request import Request, urlopen

import pyodbc
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_NAME = os.getenv("DB_NAME", "BD_SoporteTecnico")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "nomic-embed-text")
TOP_K = 5

st.set_page_config(
    page_title="Soporte Técnico Inteligente - SQL Server 2025",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


def get_db_connection() -> pyodbc.Connection:
    authentication = (
        f"UID={DB_USER};PWD={DB_PASSWORD};"
        if DB_USER and DB_PASSWORD
        else "Trusted_Connection=yes;"
    )
    conn_str = (
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        f"{authentication}"
        f"TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)


def get_embedding(user_query: str) -> list[float]:
    request = Request(
        f"{OLLAMA_URL.rstrip('/')}/api/embeddings",
        data=json.dumps({"model": OLLAMA_MODEL, "prompt": user_query}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=60) as response:
        payload = json.loads(response.read().decode())
    embedding = payload.get("embedding")
    if not isinstance(embedding, list) or len(embedding) != 768:
        raise ValueError("Ollama no devolvió un embedding válido de 768 dimensiones.")
    return embedding


def search_articles(user_query: str) -> list[tuple]:
    embedding_json = json.dumps(get_embedding(user_query), separators=(",", ":"))
    sql = """
        DECLARE @QueryVector VECTOR(768) =
            CAST(CAST(? AS NVARCHAR(MAX)) AS VECTOR(768));
        SELECT TOP (?)
            a.ArticuloID,
            a.Titulo,
            c.Nombre AS Categoria,
            a.Contenido,
            CAST(
                (1.0 - VECTOR_DISTANCE('cosine', a.EmbeddingContenido, @QueryVector))
                * 100 AS DECIMAL(5, 2)
            ) AS PorcentajeSimilitud
        FROM ArticulosSoporte AS a
        INNER JOIN Categorias AS c ON a.CategoriaID = c.CategoriaID
        WHERE a.EstadoActivo = 1
          AND a.EmbeddingContenido IS NOT NULL
        ORDER BY VECTOR_DISTANCE('cosine', a.EmbeddingContenido, @QueryVector);
    """
    with get_db_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(sql, (embedding_json, TOP_K))
        return cursor.fetchall()


def render_results(rows: list[tuple]) -> None:
    st.subheader("Artículos relevantes")
    st.caption(f"Se han encontrado {len(rows)} resultados para tu consulta.")

    for row in rows:
        _, title, category, content, raw_score = row
        score = float(raw_score or 0)
        score_percentage = max(0.0, min(score, 100.0))

        with st.container(border=True):
            title_column, score_column = st.columns([4, 1])
            with title_column:
                st.markdown(f"#### {title}")
                st.caption(f"Categoría: {category}")
            with score_column:
                st.metric("Similitud", f"{score_percentage:.2f}%")

            st.progress(score_percentage / 100.0)
            with st.expander("Ver solución"):
                st.write(content)


st.title("🔍 Soporte Técnico Inteligente")
st.markdown(
    "Encuentra soluciones en lenguaje natural mediante búsqueda semántica "
    "con SQL Server 2025 y embeddings."
)

with st.sidebar:
    st.header("Configuración")
    st.caption(f"Servidor: `{DB_SERVER}`")
    st.caption(f"Base de datos: `{DB_NAME}`")
    st.divider()
    st.markdown("**Ejemplos de consulta**")
    st.markdown("- No me deja consultar tablas")
    st.markdown("- Tengo un error de permisos")
    st.markdown("- La base de datos responde lentamente")

with st.form("search_form"):
    user_query = st.text_input(
        "¿Qué problema necesitas resolver?",
        placeholder="Ej.: no me deja consultar tablas",
        help="Describe el problema como lo explicarías a un técnico.",
    )
    search_button = st.form_submit_button(
        "🔎 Buscar solución",
        type="primary",
        use_container_width=True,
    )

if search_button:
    normalized_query = user_query.strip()
    if not normalized_query:
        st.warning("Escribe una descripción del problema antes de buscar.")
    else:
        with st.spinner("Buscando soluciones relevantes..."):
            try:
                results = search_articles(normalized_query)
            except pyodbc.InterfaceError as error:
                st.error("No se pudo abrir la conexión con SQL Server.")
                st.info(
                    "Comprueba que SQL Server y el ODBC Driver 18 estén instalados "
                    "y que los valores de `.env` sean correctos."
                )
                st.exception(error)
            except pyodbc.Error as error:
                st.error("SQL Server no pudo ejecutar la búsqueda.")
                st.info(
                    "Comprueba que exista `sp_BuscarSoporteSemantico` y que la "
                    "base de datos tenga artículos con embeddings."
                )
                st.exception(error)
            except Exception as error:
                st.error("No se pudo generar el embedding de la consulta.")
                st.info(
                    f"Comprueba que Ollama esté activo en {OLLAMA_URL} y que "
                    f"exista el modelo {OLLAMA_MODEL}."
                )
                st.exception(error)
            else:
                st.session_state["search_query"] = normalized_query
                st.session_state["search_results"] = results

if "search_results" in st.session_state:
    st.divider()
    render_results(st.session_state["search_results"])
elif not search_button:
    st.info("Escribe una consulta y pulsa «Buscar solución» para empezar.")
