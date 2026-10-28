import pyodbc
import urllib.request
import json

def main():
    print("Conectando a SQL Server 2025 (BD_SoporteTecnico)...")
    try:
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 18 for SQL Server};"
            "SERVER=localhost;"
            "DATABASE=BD_SoporteTecnico;"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
    except Exception as e:
        print(f"Error al conectar con SQL Server 2025: {e}")
        print("Asegúrate de que SQL Server esté en ejecución y ODBC Driver 18 esté instalado.")
        return

    cursor = conn.cursor()

    # Obtener los artículos activos
    cursor.execute("SELECT ArticuloID, Contenido FROM ArticulosSoporte WHERE EstadoActivo = 1")
    articulos = cursor.fetchall()

    print(f"Generando embeddings en Ollama para {len(articulos)} artículos...")

    exitos = 0
    for art_id, contenido in articulos:
        try:
            req = urllib.request.Request(
                "http://127.0.0.1:11434/api/embeddings",
                data=json.dumps({"model": "nomic-embed-text", "prompt": contenido}).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req) as response:
                res = json.loads(response.read().decode("utf-8"))
                vector_json = json.dumps(res["embedding"])
                
                # Insertar directamente en la columna VECTOR(768) de SQL Server 2025
                cursor.execute(
                    "UPDATE ArticulosSoporte SET EmbeddingContenido = CAST(? AS VECTOR(768)) WHERE ArticuloID = ?",
                    (vector_json, art_id)
                )
                exitos += 1
        except Exception as e:
            print(f"Error procesando ArticuloID {art_id}: {e}")

    conn.commit()
    conn.close()
    print(f"\n¡ÉXITO! Se han generado e insertado los vectores de 768 dimensiones para {exitos} de {len(articulos)} artículos.")

if __name__ == "__main__":
    main()
