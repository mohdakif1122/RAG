from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq 
from app.models import CHROMA_PATH, EMBEDDING_MODEL_NAME, GROQ_MODEL_NAME, GROQ_API_KEY

from langchain_core.output_parsers import StrOutputParser
from app.retriever.prompt import PROMPT_TEMPLATE, CONTEXTUALIZE_Q_SYSTEM_PROMPT 

def get_chromaDB():
    embedding_function = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    db = Chroma(
        persist_directory=str(CHROMA_PATH),
        embedding_function=embedding_function
    )
    return db

def get_llm():
    return ChatGroq(model=GROQ_MODEL_NAME, api_key=GROQ_API_KEY)

def contextualize_query(llm, query_text, chat_history):
    if not chat_history:
        return query_text

    contextualize_q_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", CONTEXTUALIZE_Q_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{question}"),
        ]
    )
    
    chain = contextualize_q_prompt | llm | StrOutputParser()
    return chain.invoke({"chat_history": chat_history, "question": query_text})

def query_rag(query_text: str, chat_history: list = []):
    
    db = get_chromaDB()
    llm = get_llm()

    rewritten_query = contextualize_query(llm, query_text, chat_history)
    
    results = db.similarity_search_with_score(rewritten_query, k=10)

    context_text = ""
    all_sources = []

    for i, (doc, score) in enumerate(results):

        print(f"\n===== RESULT {i+1} =====")
        print(f"Score: {score}")
        print(f"Source: {doc.metadata.get('source')}")
        print(doc.page_content[:1000])
        source_name = doc.metadata.get("source", "UNKNOWN")
        context_text += f"Source: {source_name}\nContent: {doc.page_content}\n\n-----\n\n"
        
        page_no = "N/A"
        if "page" in doc.metadata:
            page_no = doc.metadata["page"]
        elif "page_number" in doc.metadata:
            page_no = doc.metadata["page_number"]
        
        metadata = {
            "source": source_name,
            "author": doc.metadata.get("author", "Unknown"),
            "date": doc.metadata.get("date_of_publish", "Unknown"),
            "type": doc.metadata.get("type", "Unknown"),
            "page": page_no,
            "score" : float(score)
        }
        all_sources.append(metadata)

    prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    prompt = prompt_template.format(context=context_text, question=rewritten_query)
    print("\n================ CONTEXT ================\n")
    print(context_text[:3000])
    print("\n=========================================\n")
    
    response = llm.invoke(prompt)
    answer_text = response.content

    token_usage = response.response_metadata.get('token_usage', {})
    usage = {
        "total_tokens": int(token_usage.get("total_tokens", 0))
    }

    lowered_answer = answer_text.lower()
    
    not_found_phrases = [
        "do not contain sufficient information", 
        "insufficient information",
        "information not available",
        "does not contain the answer"
    ]
    
    is_negative_response = any(phrase in lowered_answer for phrase in not_found_phrases)

    top_source = []

    if not is_negative_response:
        top_source = all_sources
    
    return {
        "answer": answer_text,
        "usage": usage,
        "sources": all_sources
    }