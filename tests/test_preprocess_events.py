from scripts.preprocess_events import (
    get_fr_field,
    get_first_timing,
    preprocess_event,
)


def test_get_fr_field_with_dict():
    value = {"fr": "Bonjour", "en": "Hello"}

    assert get_fr_field(value) == "Bonjour"


def test_get_fr_field_with_string():
    assert get_fr_field("Texte") == "Texte"


def test_get_fr_field_with_none():
    assert get_fr_field(None) == ""


def test_get_first_timing():
    event = {
        "timings": [
            {
                "begin": "2026-01-01",
                "end": "2026-01-02",
            }
        ]
    }

    begin, end = get_first_timing(event)

    assert begin == "2026-01-01"
    assert end == "2026-01-02"


def test_get_first_timing_empty():
    begin, end = get_first_timing({})

    assert begin == ""
    assert end == ""


def test_preprocess_event_valid():
    event = {
        "uid": "123",
        "slug": "concert",
        "title": {"fr": "Concert"},
        "description": {"fr": "Très beau concert"},
        "longDescription": {"fr": "Description longue"},
        "keywords": ["musique", "concert"],
        "location": {
            "name": "Salle",
            "city": "Paris",
            "address": "1 rue de Paris",
        },
        "timings": [
            {
                "begin": "2026-01-01",
                "end": "2026-01-02",
            }
        ],
        "conditions": {"fr": "Gratuit"},
        "source_agenda_name": "OpenAgenda",
        "canonicalUrl": {"fr": "https://example.com"},
    }

    result = preprocess_event(event)

    assert result is not None
    assert result["uid"] == "123"
    assert result["title"] == "Concert"
    assert result["city"] == "Paris"
    assert "Concert" in result["text_for_embedding"]


def test_preprocess_event_missing_uid():
    event = {
        "title": {"fr": "Concert"},
        "description": {"fr": "Description"},
    }

    assert preprocess_event(event) is None


def test_preprocess_event_missing_title():
    event = {
        "uid": "123",
        "description": {"fr": "Description"},
    }

    assert preprocess_event(event) is None


def test_preprocess_event_missing_description():
    event = {
        "uid": "123",
        "title": {"fr": "Concert"},
    }

    assert preprocess_event(event) is None