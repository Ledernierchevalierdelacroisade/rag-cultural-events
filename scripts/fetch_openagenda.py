import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv()

API_KEY = os.getenv("OPENAGENDA_API_KEY")

if not API_KEY:
    raise ValueError("OPENAGENDA_API_KEY est absente du fichier .env")


DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = DATA_DIR / "events.json"


# Plusieurs agendas parisiens pour diversifier les événements
AGENDA_UIDS = {
    "jazz": 20272888,                    # JASS CLUB PARIS
    "vie_parisienne": 71750868,          # Vie parisienne
    "musique_sacree": 79340174,          # Musique Sacrée à Notre-Dame de Paris
    "expositions": 2850053,              # Expositions European Cultural Centre Paris
    "culture_chinoise": 40439664,        # Centre culturel de Chine à Paris
    "culture_taiwanaise": 12120678,      # Centre Culturel de Taiwan à Paris
    "instituts_culturels": 61665301,      # FICEP
}


HEADERS = {
    "key": API_KEY
}


def fetch_agenda_events(agenda_name, agenda_uid, max_events=100):
    """
    Récupère les événements présents ou à venir d'un agenda.
    """
    url = f"https://api.openagenda.com/v2/agendas/{agenda_uid}/events"

    events = []
    after = None

    while len(events) < max_events:
        params = {
            "size": min(50, max_events - len(events)),
            "detailed": 1,
            "relative[]": ["ongoing", "upcoming"],
        }

        if after:
            params["after"] = after

        response = requests.get(
            url,
            headers=HEADERS,
            params=params,
            timeout=30,
        )
        response.raise_for_status()

        data = response.json()
        batch = data.get("events", [])

        if not batch:
            break

        for event in batch:
            event["source_agenda_uid"] = agenda_uid
            event["source_agenda_name"] = agenda_name

        events.extend(batch)

        after = data.get("after")

        if not after:
            break

    print(f"{agenda_name} : {len(events)} événements récupérés")

    return events


def remove_duplicates(events):
    """
    Supprime les doublons à partir de l'UID OpenAgenda.
    """
    unique_events = {}

    for event in events:
        uid = event.get("uid")

        if uid:
            unique_events[uid] = event

    return list(unique_events.values())


def main():
    all_events = []

    for agenda_name, agenda_uid in AGENDA_UIDS.items():
        try:
            events = fetch_agenda_events(
                agenda_name=agenda_name,
                agenda_uid=agenda_uid,
                max_events=100,
            )
            all_events.extend(events)

        except requests.RequestException as error:
            print(
                f"Erreur pour l'agenda {agenda_name} "
                f"({agenda_uid}) : {error}"
            )

    unique_events = remove_duplicates(all_events)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            unique_events,
            file,
            ensure_ascii=False,
            indent=4,
        )

    print()
    print(f"{len(all_events)} événements récupérés au total")
    print(f"{len(unique_events)} événements uniques enregistrés")
    print(f"Fichier créé : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()