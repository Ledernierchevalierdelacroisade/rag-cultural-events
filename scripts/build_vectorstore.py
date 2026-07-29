import json
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_mistralai import MistralAIEmbeddings

load_dotenv()

INPUT_FILE = Path("data/processed_events.json")
VECTORSTORE_DIR = Path("data/faiss_index")


def load_documents():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        events = json.load(f)

    documents = []

    for event in events:
        documents.append(
            Document(
                page_content=event["text_for_embedding"],
                metadata={
                    "uid": event["uid"],
                    "slug": event["slug"],
                    "title": event["title"],
                    "location": event["location"],
                    "city": event["city"],
                    "start_date": event["start_date"],
                    "end_date": event["end_date"],
                    "source_agenda": event["source_agenda"],
                    "url": event["url"],
},
            )
        )

    return documents


def main():
    documents = load_documents()

    embeddings = MistralAIEmbeddings(model="mistral-embed")

    vectorstore = FAISS.from_documents(documents, embeddings)
    vectorstore.save_local(str(VECTORSTORE_DIR))

    print(f"{len(documents)} documents indexés avec Mistral dans {VECTORSTORE_DIR}")


if __name__ == "__main__":
    main()