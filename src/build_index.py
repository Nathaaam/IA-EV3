

import argparse
import os
import warnings


try:
    from ingest import prepare_documents, build_index
except ImportError:
    print("Error: No se pudo encontrar 'ingest.py' en la misma carpeta.")
    print("Asegúrate de tener el archivo 'src/ingest.py' que creamos en la EP1.")
    exit(1)

DEFAULT_DATA_DIR = "data/"
DEFAULT_INDEX_PATH = "data/faiss_index"
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

def main():
    """
    Script principal para construir el índice.
    Lee los argumentos de la línea de comandos y llama a las funciones de ingest.
    """
    warnings.filterwarnings("ignore", category=UserWarning) 

   
    parser = argparse.ArgumentParser(description="Construir índice FAISS para Tienda Urbana")
    
    parser.add_argument("--data_dir", 
                        default=DEFAULT_DATA_DIR, 
                        help=f"Directorio con los datos (ej. catalogo.csv, politicas.pdf). Default: {DEFAULT_DATA_DIR}")
    
    parser.add_argument("--index_path", 
                        default=DEFAULT_INDEX_PATH, 
                        help=f"Directorio donde se guardará el índice FAISS. Default: {DEFAULT_INDEX_PATH}")
    
    parser.add_argument("--embedding_model", 
                        default=DEFAULT_EMBEDDING_MODEL, 
                        help=f"Nombre del modelo de embeddings a usar. Default: {DEFAULT_EMBEDDING_MODEL}")
    
    args = parser.parse_args()

    
    if not os.path.exists(args.data_dir):
        print(f"❌ Error: El directorio de datos '{args.data_dir}' no existe.")
        print("Por favor, crea la carpeta 'data/' y añade 'catalogo.csv' y 'politicas.pdf'.")
        return

    print(f"--- Iniciando construcción de índice FAISS ---")
    print(f"Fuente de datos: {args.data_dir}")
    print(f"Destino del índice: {args.index_path}")
    print(f"Modelo de Embeddings: {args.embedding_model}")

   
    print("\n[Paso 1/2] Cargando y preparando documentos (CSV, PDF, TXT)...")
    docs = prepare_documents(args.data_dir)
    if not docs:
        print("❌ Error: No se encontraron documentos para procesar en 'data/'.")
        return
    print(f"Documentos preparados: {len(docs)}")

    
    print("\n[Paso 2/2] Creando embeddings y construyendo el índice FAISS...")
    print("Esto puede tardar un minuto la primera vez (descargando el modelo)...")
    
    try:
        build_index(docs, args.embedding_model, args.index_path)
        print(f"\n✅ ¡Éxito! Índice FAISS construido y guardado en '{args.index_path}'.")
    except Exception as e:
        print(f"\n❌ Error durante la construcción del índice: {e}")
        print("Revisa tu conexión a internet o los permisos de la carpeta.")

if __name__ == "__main__":
    main()