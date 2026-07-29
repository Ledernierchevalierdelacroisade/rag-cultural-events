import csv
import json
import os
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from rapidfuzz import fuzz

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
load_dotenv(BASE_DIR / ".env")

if not os.getenv("MISTRAL_API_KEY"):
    raise RuntimeError("La variable MISTRAL_API_KEY est absente ou vide dans le fichier .env.")

from app.rag_service import RagService
from evaluation.evaluation_dataset import EVALUATION_CASES

VECTORSTORE_DIR = BASE_DIR / "data" / "faiss_index"
RESULTS_DIR = BASE_DIR / "data" / "evaluation"
CSV_FILE = RESULTS_DIR / "evaluation_results.csv"
JSON_FILE = RESULTS_DIR / "evaluation_results.json"
SUMMARY_FILE = RESULTS_DIR / "evaluation_summary.json"

SIMILARITY_CORRECT_THRESHOLD = 0.70
SIMILARITY_PARTIAL_THRESHOLD = 0.45
DELAY_BETWEEN_CASES_SECONDS = 15

NO_RESULT_EXPRESSIONS = [
    "aucun événement", "aucune information", "je n'ai pas trouvé",
    "je ne trouve pas", "les données disponibles ne permettent pas",
    "je ne dispose pas", "pas d'événement correspondant", "aucun résultat",
]

def normalize_text(text: str) -> str:
    normalized = unicodedata.normalize("NFD", str(text).lower())
    normalized = "".join(c for c in normalized if unicodedata.category(c) != "Mn")
    normalized = re.sub(r"[^\w\s]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()

def contains_keyword(text: str, keyword: str) -> bool:
    return normalize_text(keyword) in normalize_text(text)

def detect_no_result(answer: str) -> bool:
    normalized_answer = normalize_text(answer)
    return any(normalize_text(x) in normalized_answer for x in NO_RESULT_EXPRESSIONS)

def extract_source_count(result: dict[str, Any]) -> int:
    sources = result.get("sources", [])
    return len(sources) if isinstance(sources, list) else 0

def calculate_exact_match(
    matched_keywords: list[str],
    minimum_matches: int,
    expected_no_result: bool,
    no_result_detected: bool,
) -> int:
    """
    Calcule une correspondance exacte métier sur les éléments factuels attendus.

    Pour une question classique :
    - 1 si le nombre minimal de mots-clés factuels attendus est retrouvé ;
    - 0 sinon.

    Pour un cas où aucun résultat ne doit être retourné :
    - 1 si le chatbot indique explicitement qu'il ne dispose pas
      d'information pertinente ;
    - 0 sinon.

    Cette adaptation est plus pertinente qu'une égalité stricte entre deux
    paragraphes génératifs, tout en conservant une métrique binaire.
    """
    if expected_no_result:
        return int(no_result_detected)

    return int(len(matched_keywords) >= minimum_matches)


def calculate_similarity_score(answer: str, expected_answer: str) -> float:
    if not answer.strip() or not expected_answer.strip():
        return 0.0
    return round(
        fuzz.token_set_ratio(normalize_text(answer), normalize_text(expected_answer)) / 100,
        3,
    )

def get_expected_answer(case: dict[str, Any]) -> str:
    expected_answer = str(case.get("expected_answer", "")).strip()
    return expected_answer or str(case.get("description", "")).strip()

def determine_status(
    *, answer_not_empty: bool, expected_no_result: bool,
    no_result_detected: bool, keywords_valid: bool, has_sources: bool,
    similarity_score: float, exact_match: int,
) -> str:
    if expected_no_result:
        if answer_not_empty and no_result_detected:
            return "correcte"
        if answer_not_empty:
            return "partiellement correcte"
        return "incorrecte"

    if answer_not_empty and has_sources and (
        exact_match == 1
        or similarity_score >= SIMILARITY_CORRECT_THRESHOLD
        or keywords_valid
    ):
        return "correcte"

    if answer_not_empty and (
        has_sources
        or similarity_score >= SIMILARITY_PARTIAL_THRESHOLD
        or keywords_valid
    ):
        return "partiellement correcte"

    return "incorrecte"

def evaluate_case(case: dict[str, Any], result: dict[str, Any], response_time: float) -> dict[str, Any]:
    answer = str(result.get("answer", "")).strip()
    expected_answer = get_expected_answer(case)
    expected_keywords = case.get("expected_keywords", [])

    matched_keywords = [
        keyword for keyword in expected_keywords if contains_keyword(answer, keyword)
    ]
    minimum_matches = case.get("minimum_keyword_matches", len(expected_keywords))

    if expected_keywords:
        keyword_score = len(matched_keywords) / len(expected_keywords)
        keywords_valid = len(matched_keywords) >= minimum_matches
    else:
        keyword_score = 1.0
        keywords_valid = True

    similarity_score = calculate_similarity_score(answer, expected_answer)

    answer_not_empty = len(answer) >= 20
    source_count = extract_source_count(result)
    has_sources = source_count > 0
    expected_no_result = case.get("expected_no_result", False)
    no_result_detected = detect_no_result(answer)

    exact_match = calculate_exact_match(
        matched_keywords=matched_keywords,
        minimum_matches=minimum_matches,
        expected_no_result=expected_no_result,
        no_result_detected=no_result_detected,
    )

    automatic_status = determine_status(
        answer_not_empty=answer_not_empty,
        expected_no_result=expected_no_result,
        no_result_detected=no_result_detected,
        keywords_valid=keywords_valid,
        has_sources=has_sources,
        similarity_score=similarity_score,
        exact_match=exact_match,
    )

    return {
        "id": case["id"],
        "question": case["question"],
        "expected_result": case.get("description", ""),
        "expected_answer": expected_answer,
        "answer": answer,
        "expected_keywords": expected_keywords,
        "matched_keywords": matched_keywords,
        "keyword_score": round(keyword_score, 3),
        "similarity_score": similarity_score,
        "exact_match": exact_match,
        "source_count": source_count,
        "response_time_seconds": round(response_time, 3),
        "no_result_expected": expected_no_result,
        "no_result_detected": no_result_detected,
        "automatic_status": automatic_status,
        "manual_status": "",
        "manual_comment": "",
    }

def build_technical_error_result(case: dict[str, Any], response_time: float, error: Exception) -> dict[str, Any]:
    return {
        "id": case["id"],
        "question": case["question"],
        "expected_result": case.get("description", ""),
        "expected_answer": get_expected_answer(case),
        "answer": "",
        "expected_keywords": case.get("expected_keywords", []),
        "matched_keywords": [],
        "keyword_score": 0.0,
        "similarity_score": 0.0,
        "exact_match": 0,
        "source_count": 0,
        "response_time_seconds": round(response_time, 3),
        "no_result_expected": case.get("expected_no_result", False),
        "no_result_detected": False,
        "automatic_status": "erreur technique",
        "manual_status": "",
        "manual_comment": f"Erreur : {error}",
    }

def save_csv(results: list[dict[str, Any]]) -> None:
    fieldnames = [
        "id", "question", "expected_result", "expected_answer", "answer",
        "expected_keywords", "matched_keywords", "keyword_score",
        "similarity_score", "exact_match", "source_count",
        "response_time_seconds", "no_result_expected", "no_result_detected",
        "automatic_status", "manual_status", "manual_comment",
    ]
    with CSV_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            row = result.copy()
            row["expected_keywords"] = ", ".join(result["expected_keywords"])
            row["matched_keywords"] = ", ".join(result["matched_keywords"])
            writer.writerow(row)

def save_json(results: list[dict[str, Any]]) -> None:
    with JSON_FILE.open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=4)

def calculate_summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    if total == 0:
        raise ValueError("Aucun résultat d'évaluation disponible.")

    quality_results = [
        result for result in results
        if result["automatic_status"] != "erreur technique"
    ]
    evaluated_cases = len(quality_results)
    technical_errors = total - evaluated_cases

    correct = sum(r["automatic_status"] == "correcte" for r in quality_results)
    partial = sum(r["automatic_status"] == "partiellement correcte" for r in quality_results)
    incorrect = sum(r["automatic_status"] == "incorrecte" for r in quality_results)

    if evaluated_cases:
        average_keyword_score = sum(r["keyword_score"] for r in quality_results) / evaluated_cases
        average_similarity_score = sum(r["similarity_score"] for r in quality_results) / evaluated_cases
        exact_match_count = sum(r["exact_match"] for r in quality_results)
        exact_match_rate = exact_match_count / evaluated_cases
        average_response_time = sum(r["response_time_seconds"] for r in quality_results) / evaluated_cases
        cases_with_sources = sum(r["source_count"] > 0 for r in quality_results)
        automatic_success_rate = correct / evaluated_cases
        source_coverage_rate = cases_with_sources / evaluated_cases
    else:
        average_keyword_score = average_similarity_score = exact_match_rate = 0.0
        average_response_time = automatic_success_rate = source_coverage_rate = 0.0
        exact_match_count = cases_with_sources = 0

    return {
        "total_cases": total,
        "evaluated_cases": evaluated_cases,
        "technical_errors": technical_errors,
        "correct_answers": correct,
        "partially_correct_answers": partial,
        "incorrect_answers": incorrect,
        "automatic_success_rate": round(automatic_success_rate, 3),
        "average_keyword_score": round(average_keyword_score, 3),
        "average_similarity_score": round(average_similarity_score, 3),
        "exact_match_count": exact_match_count,
        "exact_match_rate": round(exact_match_rate, 3),
        "average_response_time_seconds": round(average_response_time, 3),
        "cases_with_sources": cases_with_sources,
        "source_coverage_rate": round(source_coverage_rate, 3),
    }

def save_summary(summary: dict[str, Any]) -> None:
    with SUMMARY_FILE.open("w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=4)

def display_summary(summary: dict[str, Any]) -> None:
    print("\n" + "=" * 60)
    print("RÉSUMÉ DE L'ÉVALUATION")
    print("=" * 60)
    print(f"Nombre total de cas : {summary['total_cases']}")
    print(f"Cas évalués : {summary['evaluated_cases']}")
    print(f"Erreurs techniques : {summary['technical_errors']}")
    print(f"Réponses correctes : {summary['correct_answers']}")
    print(f"Réponses partiellement correctes : {summary['partially_correct_answers']}")
    print(f"Réponses incorrectes : {summary['incorrect_answers']}")
    print(f"Taux de réussite automatique : {summary['automatic_success_rate'] * 100:.1f} %")
    print(f"Couverture moyenne des mots-clés : {summary['average_keyword_score'] * 100:.1f} %")
    print(f"Score moyen de similarité : {summary['average_similarity_score'] * 100:.1f} %")
    print(
        f"Taux d'Exact Match : {summary['exact_match_rate'] * 100:.1f} % "
        f"({summary['exact_match_count']}/{summary['evaluated_cases']})"
    )
    print(f"Temps de réponse moyen : {summary['average_response_time_seconds']:.2f} secondes")
    print(f"Couverture des sources : {summary['source_coverage_rate'] * 100:.1f} %")

def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    if len(EVALUATION_CASES) < 20:
        print(
            f"ATTENTION : {len(EVALUATION_CASES)} cas seulement. "
            "L'objectif demandé est de 20."
        )

    print("Chargement du système RAG...")
    rag_service = RagService(vectorstore_dir=VECTORSTORE_DIR, k=3)
    results: list[dict[str, Any]] = []

    for index, case in enumerate(EVALUATION_CASES, start=1):
        print(f"\n[{index}/{len(EVALUATION_CASES)}] {case['question']}")
        start_time = time.perf_counter()

        try:
            rag_result = rag_service.answer(case["question"])
            response_time = time.perf_counter() - start_time
            evaluation_result = evaluate_case(case, rag_result, response_time)

            print(f"Statut automatique : {evaluation_result['automatic_status']}")
            print(f"Similarité : {evaluation_result['similarity_score'] * 100:.1f} %")
            print(f"Exact Match : {evaluation_result['exact_match']}")
            print(f"Mots-clés trouvés : {evaluation_result['matched_keywords']}")
            print(f"Sources récupérées : {evaluation_result['source_count']}")

        except Exception as error:
            response_time = time.perf_counter() - start_time
            evaluation_result = build_technical_error_result(case, response_time, error)
            print(f"Erreur pendant l'évaluation : {error}")

        results.append(evaluation_result)

        if index < len(EVALUATION_CASES):
            print(f"Pause {DELAY_BETWEEN_CASES_SECONDS} secondes...")
            time.sleep(DELAY_BETWEEN_CASES_SECONDS)

    save_csv(results)
    save_json(results)
    summary = calculate_summary(results)
    save_summary(summary)
    display_summary(summary)

    print("\nFichiers générés :")
    print(f"- {CSV_FILE}")
    print(f"- {JSON_FILE}")
    print(f"- {SUMMARY_FILE}")

if __name__ == "__main__":
    main()