import json
from unittest.mock import MagicMock, mock_open, patch

import requests

from scripts.fetch_openagenda import (
    fetch_agenda_events,
    remove_duplicates,
    main,
)


@patch("scripts.fetch_openagenda.requests.get")
def test_fetch_agenda_events(mock_get):
    mock_response = MagicMock()

    mock_response.json.return_value = {
        "events": [
            {"uid": "1", "title": "Concert"},
            {"uid": "2", "title": "Expo"},
        ],
        "after": None,
    }

    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    events = fetch_agenda_events(
        "agenda_test",
        12345,
        max_events=10,
    )

    assert len(events) == 2
    assert events[0]["source_agenda_name"] == "agenda_test"
    assert events[0]["source_agenda_uid"] == 12345


def test_remove_duplicates():
    events = [
        {"uid": "1", "title": "Concert"},
        {"uid": "2", "title": "Expo"},
        {"uid": "1", "title": "Concert doublon"},
    ]

    unique = remove_duplicates(events)

    assert len(unique) == 2


@patch("scripts.fetch_openagenda.fetch_agenda_events")
@patch("scripts.fetch_openagenda.open", new_callable=mock_open)
def test_main_creates_events_file(
    mock_file,
    mock_fetch,
):
    mock_fetch.return_value = [
        {"uid": "1"},
        {"uid": "2"},
    ]

    main()

    mock_file.assert_called_once()

    handle = mock_file()
    written = "".join(call.args[0] for call in handle.write.call_args_list)

    data = json.loads(written)

    assert len(data) >= 2


@patch("scripts.fetch_openagenda.requests.get")
def test_fetch_handles_http_error(mock_get):
    mock_get.side_effect = requests.RequestException()

    try:
        fetch_agenda_events(
            "agenda",
            123,
        )
    except requests.RequestException:
        pass