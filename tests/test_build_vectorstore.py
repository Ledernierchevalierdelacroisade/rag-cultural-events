import json
from unittest.mock import MagicMock, mock_open, patch

from langchain_core.documents import Document

from scripts.build_vectorstore import load_documents, main


@patch(
    "scripts.build_vectorstore.open",
    new_callable=mock_open,
    read_data="[]",
)
def test_load_documents_with_empty_file(mock_file):
    documents = load_documents()

    assert documents == []
    mock_file.assert_called_once()


@patch(
    "scripts.build_vectorstore.open",
    new_callable=mock_open,
)
def test_load_documents_creates_langchain_documents(mock_file):
    events = [
        {
            "uid": "event-123",
            "slug": "concert-jazz",
            "title": "Concert de jazz",
            "location": "Salle municipale",
            "city": "Aurillac",
            "start_date": "2026-08-01",
            "end_date": "2026-08-01",
            "source_agenda": "OpenAgenda",
            "url": "https://example.com/concert",
            "text_for_embedding": (
                "Titre : Concert de jazz\n"
                "Ville : Aurillac"
            ),
        }
    ]

    mock_file.return_value.read.return_value = json.dumps(events)

    documents = load_documents()

    assert len(documents) == 1
    assert isinstance(documents[0], Document)

    assert documents[0].page_content == (
        "Titre : Concert de jazz\n"
        "Ville : Aurillac"
    )

    assert documents[0].metadata["uid"] == "event-123"
    assert documents[0].metadata["title"] == "Concert de jazz"
    assert documents[0].metadata["city"] == "Aurillac"
    assert documents[0].metadata["url"] == (
        "https://example.com/concert"
    )


@patch(
    "scripts.build_vectorstore.open",
    new_callable=mock_open,
)
def test_load_documents_creates_one_document_per_event(mock_file):
    events = [
        {
            "uid": "1",
            "slug": "event-1",
            "title": "Événement 1",
            "location": "Lieu 1",
            "city": "Paris",
            "start_date": "2026-08-01",
            "end_date": "2026-08-01",
            "source_agenda": "Agenda 1",
            "url": "https://example.com/1",
            "text_for_embedding": "Texte 1",
        },
        {
            "uid": "2",
            "slug": "event-2",
            "title": "Événement 2",
            "location": "Lieu 2",
            "city": "Lyon",
            "start_date": "2026-08-02",
            "end_date": "2026-08-02",
            "source_agenda": "Agenda 2",
            "url": "https://example.com/2",
            "text_for_embedding": "Texte 2",
        },
    ]

    mock_file.return_value.read.return_value = json.dumps(events)

    documents = load_documents()

    assert len(documents) == 2
    assert documents[0].page_content == "Texte 1"
    assert documents[1].page_content == "Texte 2"


@patch("scripts.build_vectorstore.FAISS")
@patch("scripts.build_vectorstore.MistralAIEmbeddings")
@patch("scripts.build_vectorstore.load_documents")
def test_main_builds_and_saves_vectorstore(
    mock_load_documents,
    mock_embeddings_class,
    mock_faiss,
):
    documents = [
        Document(
            page_content="Texte à vectoriser",
            metadata={"uid": "123"},
        )
    ]

    mock_load_documents.return_value = documents

    mock_embeddings = MagicMock()
    mock_embeddings_class.return_value = mock_embeddings

    mock_vectorstore = MagicMock()
    mock_faiss.from_documents.return_value = mock_vectorstore

    main()

    mock_embeddings_class.assert_called_once_with(
        model="mistral-embed"
    )

    mock_faiss.from_documents.assert_called_once_with(
        documents,
        mock_embeddings,
    )

    mock_vectorstore.save_local.assert_called_once_with(
        "data\\faiss_index"
    )


@patch("scripts.build_vectorstore.FAISS")
@patch("scripts.build_vectorstore.MistralAIEmbeddings")
@patch("scripts.build_vectorstore.load_documents")
def test_main_does_not_call_real_mistral_or_faiss(
    mock_load_documents,
    mock_embeddings_class,
    mock_faiss,
):
    mock_load_documents.return_value = []

    mock_embeddings_class.return_value = MagicMock()

    mock_vectorstore = MagicMock()
    mock_faiss.from_documents.return_value = mock_vectorstore

    main()

    assert mock_embeddings_class.called
    assert mock_faiss.from_documents.called
    assert mock_vectorstore.save_local.called