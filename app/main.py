from langchain_core.messages import HumanMessage, AIMessage
from app.retriever.query import query_rag
from update_db import start
from app.ingestion.ingest_local import ingest_local_data
from app.ingestion.ingest_cloud2 import ingest_cloud_data


def token_usage(usage_data):
    if not usage_data:
        return
    total_tokens = usage_data.get('total_tokens', 0)
    print(f"Total Tokens:  {total_tokens}")

def print_sources(sources):
    if not sources:
        print("Source : No data found")
        return
    
    for src in sources:
        name = src.get('source', 'Unknown')
        doc_type = src.get('type', 'Unknown')
        page = src.get('page', 'N/A')
        print(f"source name : {name},\nType: {doc_type},\nPage: {page}")

def start_chatbot():
    chat_history = []

    while True:
        try:
            query_text = input("Query: ").strip()
        except KeyboardInterrupt:
            break

        if query_text.lower() == "q":
            print("Goodbye!")
            break

        if not query_text:
            continue

        try:
            response = query_rag(query_text,chat_history)
            print(f"\nRAG: {response['answer']}\n")
            
            print_sources(response.get("sources"))
            token_usage(response.get("usage"))

            chat_history.append(HumanMessage(content=query_text))
            chat_history.append(AIMessage(content=response['answer']))

        except Exception as e:
            print(f"\nError processing query: {e}")

if __name__ == "__main__":
    # ingest_local_data() 
    start()
    start_chatbot()
