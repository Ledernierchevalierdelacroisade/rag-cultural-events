import subprocess
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.logging_config import write_rag_log
from app.rag_service import RagService


load_dotenv()

app = FastAPI(
    title="RAG Cultural Events API",
    description="API de recommandation d'événements culturels à Paris.",
    version="1.0.0",
)


# Racine du projet : rag-cultural-events/
BASE_DIR = Path(__file__).resolve().parent.parent

VECTORSTORE_DIR = BASE_DIR / "data" / "faiss_index"


# Service métier RAG centralisé
rag_service = RagService(
    vectorstore_dir=VECTORSTORE_DIR,
    k=3,
)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def root():
    """
    Vérifie que l'API est opérationnelle.
    """
    return {
        "message": "API RAG Cultural Events opérationnelle"
    }
    
@app.get("/health")
def health():
    """
    Vérifie l'état général de l'API et la disponibilité
    de l'index vectoriel FAISS.
    """
    vectorstore_available = VECTORSTORE_DIR.exists()

    return {
        "status": "healthy" if vectorstore_available else "degraded",
        "api": "available",
        "vectorstore": {
            "available": vectorstore_available,
            "path": str(VECTORSTORE_DIR),
        },
    }


@app.get("/metadata")
def metadata():
    """
    Retourne les principales informations techniques
    et métier du système RAG.
    """
    vectorstore_available = VECTORSTORE_DIR.exists()

    return {
        "application": "RAG Cultural Events API",
        "version": app.version,
        "domain": "Événements culturels à Paris",
        "embedding_model": "mistral-embed",
        "vectorstore": "FAISS",
        "retrieved_documents": 3,
        "vectorstore_available": vectorstore_available,
        "endpoints": {
            "ask": "POST /ask",
            "rebuild": "POST /rebuild",
            "health": "GET /health",
            "metadata": "GET /metadata",
        },
    }


@app.post("/ask")
def ask(request: QuestionRequest):
    """
    Reçoit une question utilisateur et retourne une réponse
    générée à partir des événements retrouvés dans FAISS.
    """
    start_time = time.perf_counter()

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="La question ne peut pas être vide.",
        )

    try:
        rag_result = rag_service.answer(question)

        answer = rag_result["answer"]
        sources = rag_result["sources"]

        response_time_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        write_rag_log(
            {
                "question": question,
                "answer": answer,
                "response_time_ms": response_time_ms,
                "sources": sources,
                "retrieved_document_count": len(sources),
                "status": "success",
            }
        )

        return {
            "question": question,
            "answer": answer,
            "response_time_ms": response_time_ms,
            "sources": sources,
        }

    except Exception as error:
        response_time_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        write_rag_log(
            {
                "question": question,
                "response_time_ms": response_time_ms,
                "status": "error",
                "error_type": type(error).__name__,
                "error_message": str(error),
            }
        )

        raise HTTPException(
            status_code=500,
            detail="Une erreur est survenue pendant la génération.",
        ) from error


@app.post("/rebuild")
def rebuild_vectorstore():
    """
    Récupère les événements OpenAgenda, les prétraite,
    reconstruit l'index FAISS puis recharge le service RAG.
    """
    scripts = [
        BASE_DIR / "scripts" / "fetch_openagenda.py",
        BASE_DIR / "scripts" / "preprocess_events.py",
        BASE_DIR / "scripts" / "build_vectorstore.py",
    ]

    execution_results = []

    try:
        for script in scripts:
            result = subprocess.run(
                [sys.executable, str(script)],
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                check=True,
            )

            execution_results.append(
                {
                    "script": script.name,
                    "output": result.stdout.strip(),
                }
            )

        # Recharge immédiatement le nouvel index FAISS
        rag_service.reload()

        return {
            "status": "success",
            "message": (
                "Les événements ont été actualisés et "
                "la base vectorielle a été reconstruite."
            ),
            "steps": execution_results,
        }

    except subprocess.CalledProcessError as error:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "La reconstruction a échoué.",
                "command": " ".join(
                    str(value)
                    for value in error.cmd
                ),
                "stdout": error.stdout,
                "stderr": error.stderr,
            },
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur pendant le rechargement : {error}",
        ) from error