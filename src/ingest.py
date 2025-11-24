# src/ingest.py

import os
import pickle
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
from pypdf import PdfReader
from tqdm import tqdm


CHUNK_SIZE = 400
CHUNK_OVERLAP = 50

def load_catalog(csv_path: str):
    """Carga el catálogo desde un archivo CSV."""
    if not os.path.exists(csv_path):
        print(f"Advertencia: No se encontró {csv_path}. Omitiendo catálogo.")
        return pd.DataFrame()
    try:
        return pd.read_csv(csv_path, dtype=str).fillna("")
    except Exception as e:
        print(f"Error al leer {csv_path}: {e}")
        return pd.DataFrame()

def load_pdf_text(pdf_path: str) -> str:
    """Extrae texto de un archivo PDF."""
    if not os.path.exists(pdf_path):
        print(f"Advertencia: No se encontró {pdf_path}. Omitiendo PDF.")
        return ""
    try:
        reader = PdfReader(pdf_path)
        pages = [p.extract_text() or "" for p in reader.pages]
        return "\n".join(pages)
    except Exception as e:
        print(f"Error al leer {pdf_path}: {e}")
        return ""

def load_faqs(faqs_path: str) -> list:
    """Carga FAQs desde un archivo de texto, una por línea."""
    if not os.path.exists(faqs_path):
        print(f"Advertencia: No se encontró {faqs_path}. Omitiendo FAQs.")
        return []
    try:
        with open(faqs_path, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"Error al leer {faqs_path}: {e}")
        return []

def chunk_text(text: str, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Divide un texto largo en chunks más pequeños."""
    tokens = text.split() 
    chunks = []
    i = 0
    while i < len(tokens):
        chunk_tokens = tokens[i:i+chunk_size]
        chunks.append(" ".join(chunk_tokens))
        i += chunk_size - overlap
    return chunks

def prepare_documents(data_dir: str):
    """
    Prepara todos los documentos de 'data_dir' (CSV, PDF, TXT)
    en un formato unificado de {'source', 'id', 'text'}.
    """
    docs = []
    
    
    cat_path = os.path.join(data_dir, "catalogo.csv")
    df = load_catalog(cat_path)
    for _, r in df.iterrows():
        
        text = f"Producto: {r.get('nombre','')}\nDescripción: {r.get('descripcion','')}\nPrecio: ${r.get('precio','')}\nStock: {r.get('stock','')}\nTallas: {r.get('tallas','')}"
        docs.append({"source": "catalogo", "id": r.get("id"), "text": text})

    
    pdf_path = os.path.join(data_dir, "politicas.pdf")
    text_politicas = load_pdf_text(pdf_path)
    if text_politicas:
        
        chunks_pdf = chunk_text(text_politicas)
        for i, chunk in enumerate(chunks_pdf):
            docs.append({"source": "politicas", "id": f"politicas_chunk_{i}", "text": chunk})

    
    faqs_path = os.path.join(data_dir, "faqs.txt")
    faqs_list = load_faqs(faqs_path)
    for i, faq in enumerate(faqs_list):
        docs.append({"source":"faqs", "id": f"faq_{i}", "text": faq})

    return docs

def build_index(docs, embedding_model_name, index_path):
    """
    Construye el índice FAISS a partir de los documentos
    y lo guarda en 'index_path'.
    """
    if not docs:
        print("Error: No hay documentos para indexar.")
        return

    model = SentenceTransformer(embedding_model_name)
    
    texts_to_embed = [doc["text"] for doc in docs]
    metadatas = [{"source": doc["source"], "id": doc["id"]} for doc in docs]

    print(f"Calculando embeddings para {len(texts_to_embed)} chunks de texto...")
    
    
    embeddings = model.encode(texts_to_embed, show_progress_bar=True, convert_to_numpy=True)
    
    dim = embeddings.shape[1]
    
    
    index = faiss.IndexFlatL2(dim)
    
    
    index.add(embeddings)
    
    
    os.makedirs(index_path, exist_ok=True)
    
    
    faiss.write_index(index, os.path.join(index_path, "index.faiss"))
    
    
    with open(os.path.join(index_path, "metadatas.pkl"), "wb") as f:
        pickle.dump({"texts": texts_to_embed, "metadatas": metadatas}, f)