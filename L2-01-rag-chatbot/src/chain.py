from langchain_ollama import ChatOllama
from retriever import get_retriever


# Create the local LLM
llm = ChatOllama(
    model="gemma3:1b",
    temperature=0
)


# Get ChromaDB retriever
retriever = get_retriever()


def ask_question(question):

    # Retrieve relevant documents
    documents = retriever.invoke(question)

    # Combine retrieved chunks
    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    # RAG prompt
    prompt = f"""
You are a document-based question answering assistant.

Answer the question using ONLY the provided context.

Give a clear and complete answer using the information available
in the context. Do not add information from your own knowledge.

If the context does not contain enough information to answer the
question, say exactly:

"I don't know based on the provided documents."

Context:
{context}

Question:
{question}

Answer:
"""

    # Generate answer
    response = llm.invoke(prompt)

    return response.content, documents


# Test the RAG chain
if __name__ == "__main__":

    question = "What is the role of Generative AI?"

    answer, documents = ask_question(question)

    print("\nAnswer:")
    print(answer)

    print("\nSources:")

    # Show unique sources
    sources = set()

    for document in documents:
        source = document.metadata.get("source")

        if source:
            sources.add(source)

    for source in sources:
        print(source)