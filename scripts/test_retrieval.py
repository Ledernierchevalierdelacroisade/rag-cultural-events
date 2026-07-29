from pathlib import Path

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_mistralai import MistralAIEmbeddings

load_dotenv()

VECTORSTORE_DIR = Path("data/faiss_index")


def main():
    embeddings = MistralAIEmbeddings(model="mistral-embed")

    vectorstore = FAISS.load_local(
        str(VECTORSTORE_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )

    query = "Je cherche un événement culturel à Marseille avec de la danse ou de la musique."

    results = vectorstore.similarity_search(query, k=3)

    for i, doc in enumerate(results, start=1):
        print(f"\n--- Résultat {i} ---")
        print(doc.page_content)
        print(doc.metadata)


if __name__ == "__main__":
    main()