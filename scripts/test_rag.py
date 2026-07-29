from pathlib import Path

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_mistralai import MistralAIEmbeddings, ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

VECTORSTORE_DIR = Path("data/faiss_index")

embeddings = MistralAIEmbeddings(model="mistral-embed")

vectorstore = FAISS.load_local(
    str(VECTORSTORE_DIR),
    embeddings,
    allow_dangerous_deserialization=True,
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

question = "Je cherche une activité à faire ce week-end à Marseille autour de la musique."

docs = retriever.invoke(question)

context = "\n\n".join(doc.page_content for doc in docs)

prompt = ChatPromptTemplate.from_template(
"""
Tu es un assistant qui recommande des événements culturels.

Contexte :
{context}

Question :
{question}

Réponds uniquement avec les informations présentes dans le contexte.
"""
)

llm = ChatMistralAI(
    model="mistral-large-latest",
    temperature=0
)

chain = prompt | llm

response = chain.invoke({
    "context": context,
    "question": question
})

print(response.content)