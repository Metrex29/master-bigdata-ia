import pyodbc
import urllib.request
import json

print("Conectando a SQL Server 2025 (BD_SoporteTecnico)...")
try:
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=localhost;"
        "DATABASE=BD_SoporteTecnico;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    cursor = conn.cursor()
except Exception as e:
    print(f"Error conectando a la base de datos: {e}")
    exit(1)

cursor.execute("SELECT ArticuloID, Contenido FROM ArticulosSoporte WHERE EstadoActivo = 1")
articulos = cursor.fetchall()

print(f"Generando embeddings en Ollama para {len(articulos)} artículos...")

exitos = 0
for art_id, contenido in articulos:
    try:
        # Petición HTTP directa a Ollama
        req = urllib.request.Request(
            "http://127.0.0.1:11434/api/embeddings",
            data=json.dumps({"model": "nomic-embed-text", "prompt": contenido}).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            vector_json = json.dumps(res["embedding"])
            
            # Pasamos el literal directamente como VARCHAR/NVARCHAR para evitar que ODBC lo enlace como ntext
            sql_query = f"UPDATE ArticulosSoporte SET EmbeddingContenido = CAST('{vector_json}' AS VECTOR(768)) WHERE ArticuloID = {art_id}"
            cursor.execute(sql_query)
            exitos += 1
            print(f"ArticuloID {art_id} vectorizado correctamente.")
    except Exception as e:
        print(f"Error procesando ArticuloID {art_id}: {e}")

conn.commit()
conn.close()
print(f"\n¡ÉXITO! Se han generado e insertado los vectores de 768 dimensiones para {exitos} de {len(articulos)} artículos.")
