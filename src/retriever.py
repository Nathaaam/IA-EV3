
import os
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings


def query_rag(query: str) -> str:
    """
    Busca en el índice FAISS y devuelve el texto relevante.
    """
    try:
        embeddings = OpenAIEmbeddings()
        
        if os.path.exists("faiss_index"):
            
            vectorstore = FAISS.load_local(
                "faiss_index", 
                embeddings, 
                allow_dangerous_deserialization=True
            )
            
            docs = vectorstore.similarity_search(query, k=3)
            
            context = "\n".join([d.page_content for d in docs])
            return context
        else:
            return "Error: No se encontró el índice vectoriales (carpeta 'faiss_index')."
            
    except Exception as e:
        return f"Error buscando en RAG: {str(e)}"