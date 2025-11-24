
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferMemory
from langchain.agents import AgentExecutor, create_openai_tools_agent
from src.tools import get_rag_tool, get_writing_tool

try:
    from src.tools import get_rag_tool, get_writing_tool
except ImportError:
    print("Error: No se pudo importar 'get_rag_tool' o 'get_writing_tool' desde 'src.tools'.")
    print("Asegúrate de que 'src/tools.py' exista y tenga ambas funciones.")
    exit(1)


load_dotenv()

def main():
    """
    Función principal para configurar y ejecutar el Agente de Tienda Urbana.
    """
    
    
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY no encontrada en .env")
        print("El agente no puede funcionar sin una API Key.")
        print("Crea un archivo .env y añade tu clave (ver .env.example).")
        return

    print("--- 🤖 Iniciando Agente de Tienda Urbana (EP2) ---")

    llm = ChatOpenAI(model_name=os.getenv("MODEL_NAME", "gpt-4o-mini"), temperature=0)

    
    print("Cargando herramienta de consulta RAG (Tool 1)...")
    rag_tool = get_rag_tool()
    
    print("Cargando herramienta de escritura (Tool 2)...")
    writing_tool = get_writing_tool()
    
    
    tools = [rag_tool, writing_tool]
    
    print(f"✅ Herramientas cargadas: {[tool.name for tool in tools]}")

   
    memory = ConversationBufferMemory(
        memory_key="chat_history", 
        return_messages=True 
    )
    print("✅ Memoria de conversación configurada.")

   
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "Eres un asistente de 'Tienda Urbana'. Eres amable, servicial y experto en moda urbana. "
            "Responde las preguntas del cliente de la mejor manera posible. "
            "Tienes acceso a las siguientes herramientas:"
        )),
        
        MessagesPlaceholder(variable_name="chat_history"),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_openai_tools_agent(llm, tools, prompt)

    agent_executor = AgentExecutor(
        agent=agent, 
        tools=tools, 
        memory=memory, 
        verbose=True, 
        handle_parsing_errors=True 
    )
    
    print("\n--- ✅ Agente listo. ¡Puedes empezar a chatear! ---")
    print("Escribe 'salir' para terminar.")

    
    while True:
        try:
            query = input("\n👤 Cliente: ")
            if query.lower().strip() == 'salir':
                print("¡Hasta luego! 👋")
                break
            
            if not query:
                continue

            
            result = agent_executor.invoke({
                "input": query
            })
            
            
            print(f"\n🤖 Asistente: {result['output']}")

        except KeyboardInterrupt:
            print("\nSaliendo...")
            break
        except Exception as e:
            print(f"Ocurrió un error inesperado: {e}")


if __name__ == "__main__":
    main()