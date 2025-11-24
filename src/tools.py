
import sys
import os
from langchain.agents import tool
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser


try:
    
    from src.retriever import query_rag
    from src.prompts import EMAIL_WRITER_TEMPLATE
except ImportError:
    try:
        
        from .retriever import query_rag
        from .prompts import EMAIL_WRITER_TEMPLATE
    except ImportError:
        
        import retriever
        import prompts
        query_rag = retriever.query_rag
        EMAIL_WRITER_TEMPLATE = prompts.EMAIL_WRITER_TEMPLATE



@tool
def consulta_catalogo_y_politicas(pregunta: str) -> str:
    """
    Útil para responder preguntas sobre productos, stock, precios, 
    tallas disponibles y políticas de devolución o garantía.
    """
    return query_rag(pregunta)

@tool
def redactor_correo_soporte(instrucciones: str) -> str:
    """
    Útil para redactar borradores de correos electrónicos formales.
    """
    prompt = PromptTemplate(
        template=EMAIL_WRITER_TEMPLATE,
        input_variables=["instrucciones"]
    )
    llm = ChatOpenAI(temperature=0.7, model="gpt-4o-mini")
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"instrucciones": instrucciones})



def get_rag_tool():
    return consulta_catalogo_y_politicas

def get_writing_tool():
    return redactor_correo_soporte