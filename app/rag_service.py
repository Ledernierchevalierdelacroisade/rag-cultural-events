from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_mistralai import ChatMistralAI, MistralAIEmbeddings


class RagService:
    def __init__(self, vectorstore_dir: Path, k: int = 3):
        self.vectorstore_dir = vectorstore_dir
        self.k = k

        self.embeddings = MistralAIEmbeddings(
            model="mistral-embed"
        )

        self.llm = ChatMistralAI(
            model="mistral-large-latest",
            temperature=0,
        )

        self.prompt = ChatPromptTemplate.from_template(
            """
Tu es un assistant spécialisé dans la recommandation
d'événements culturels.

Réponds uniquement à partir du contexte fourni.

Pour chaque événement recommandé, indique si disponible :

- le nom ;
- le lieu ;
- la date et les horaires ;
- les conditions ou tarifs ;
- une courte description ;
- le lien.

Si aucun événement n'est suffisamment pertinent,
dis-le clairement.

N'invente jamais d'information absente du contexte.

Contexte :
{context}

Question :
{question}

Réponse :
"""
        )

        self.retriever = self._load_retriever()

    def _load_retriever(self):
        if not self.vectorstore_dir.exists():
            raise FileNotFoundError(
                "L'index FAISS est introuvable."
            )

        vectorstore = FAISS.load_local(
            str(self.vectorstore_dir),
            self.embeddings,
            allow_dangerous_deserialization=True,
        )

        return vectorstore.as_retriever(
            search_kwargs={"k": self.k}
        )

    def reload(self):
        self.retriever = self._load_retriever()

    def answer(self, question: str):
        docs = self.retriever.invoke(question)

        context = "\n\n".join(
            doc.page_content
            for doc in docs
        )

        chain = self.prompt | self.llm

        response = chain.invoke(
            {
                "context": context,
                "question": question,
            }
        )

        return {
            "answer": response.content,
            "sources": [
                doc.metadata
                for doc in docs
            ],
            "contexts": [
                doc.page_content
                for doc in docs
            ],
        }