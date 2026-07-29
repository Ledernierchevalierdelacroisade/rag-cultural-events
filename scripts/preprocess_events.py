import json
from pathlib import Path


INPUT_FILE = Path("data/events.json")
OUTPUT_FILE = Path("data/processed_events.json")


def get_fr_field(value):
    """Récupère un champ français pouvant être un texte ou un dictionnaire."""
    if isinstance(value, dict):
        return value.get("fr", "") or value.get("en", "")
    if isinstance(value, str):
        return value
    return ""


def get_first_timing(event):
    """Récupère les premières dates disponibles."""
    timings = event.get("timings", [])

    if not timings:
        return "", ""

    first_timing = timings[0]

    return (
        first_timing.get("begin", ""),
        first_timing.get("end", ""),
    )


def preprocess_event(event):
    title = get_fr_field(event.get("title"))
    description = get_fr_field(event.get("description"))
    long_description = get_fr_field(event.get("longDescription"))

    location_data = event.get("location") or {}
    location = location_data.get("name", "")
    city = location_data.get("city", "")
    address = location_data.get("address", "")

    uid = event.get("uid")
    slug = event.get("slug", "")

    start_date, end_date = get_first_timing(event)

    keywords = event.get("keywords", [])
    if not isinstance(keywords, list):
        keywords = []

    conditions = get_fr_field(event.get("conditions"))
    source_agenda = event.get("source_agenda_name", "")

    canonical_url = event.get("canonicalUrl", "")
    if isinstance(canonical_url, dict):
        canonical_url = canonical_url.get("fr", "")

    if not title or not description or not uid:
        return None

    text_for_embedding = f"""
Titre : {title}
Description : {description}
Description détaillée : {long_description}
Catégories et mots-clés : {", ".join(keywords)}
Lieu : {location}
Ville : {city}
Adresse : {address}
Date de début : {start_date}
Date de fin : {end_date}
Conditions et tarifs : {conditions}
Agenda source : {source_agenda}
Lien : {canonical_url}
""".strip()

    return {
        "uid": uid,
        "slug": slug,
        "title": title,
        "description": description,
        "long_description": long_description,
        "keywords": keywords,
        "location": location,
        "city": city,
        "address": address,
        "start_date": start_date,
        "end_date": end_date,
        "conditions": conditions,
        "source_agenda": source_agenda,
        "url": canonical_url,
        "text_for_embedding": text_for_embedding,
    }


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        events = json.load(file)

    processed_events = []

    for event in events:
        processed_event = preprocess_event(event)

        if processed_event:
            processed_events.append(processed_event)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            processed_events,
            file,
            ensure_ascii=False,
            indent=4,
        )

    removed_count = len(events) - len(processed_events)

    print(f"{len(processed_events)} événements préprocessés.")
    print(f"{removed_count} événements incomplets écartés.")
    print(f"Fichier créé : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()