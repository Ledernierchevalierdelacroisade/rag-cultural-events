import json
from pathlib import Path

from langchain_core.documents import Document


INPUT_FILE = Path("data/events.json")


with open(INPUT_FILE, "r", encoding="utf-8") as f:
    events = json.load(f)

documents = []

for event in events:

    title = event.get("title", {}).get("fr", "")

    description = event.get("description", {}).get("fr", "")

    document = Document(
        page_content=f"{title}\n\n{description}",
        metadata={
            "uid": event.get("uid"),
            "slug": event.get("slug")
        }
    )

    documents.append(document)

print(f"{len(documents)} documents créés.")

print()

print(documents[0])