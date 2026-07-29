import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "data" / "evaluation"

RESULTS_CSV = RESULTS_DIR / "evaluation_results.csv"
SUMMARY_JSON = RESULTS_DIR / "evaluation_summary.json"

REPORT_CSV = RESULTS_DIR / "evaluation_report.csv"
STATUS_CHART = RESULTS_DIR / "status_distribution.png"
RESPONSE_TIME_CHART = RESULTS_DIR / "response_times.png"
METRICS_CHART = RESULTS_DIR / "global_metrics.png"


def load_data() -> tuple[pd.DataFrame, dict]:
    """Charge les résultats détaillés et le résumé global."""
    if not RESULTS_CSV.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {RESULTS_CSV}\n"
            "Lancez d'abord : python evaluation/evaluate_rag.py"
        )

    if not SUMMARY_JSON.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {SUMMARY_JSON}\n"
            "Lancez d'abord : python evaluation/evaluate_rag.py"
        )

    dataframe = pd.read_csv(RESULTS_CSV)

    with SUMMARY_JSON.open("r", encoding="utf-8") as file:
        summary = json.load(file)

    return dataframe, summary


def create_report_table(dataframe: pd.DataFrame) -> None:
    """Crée un tableau CSV simplifié pour le rapport."""
    selected_columns = [
        "id",
        "question",
        "automatic_status",
        "keyword_score",
        "source_count",
        "response_time_seconds",
        "manual_status",
        "manual_comment",
    ]

    available_columns = [
        column
        for column in selected_columns
        if column in dataframe.columns
    ]

    report = dataframe[available_columns].copy()

    report.rename(
        columns={
            "id": "Identifiant",
            "question": "Question",
            "automatic_status": "Statut automatique",
            "keyword_score": "Score mots-clés",
            "source_count": "Nombre de sources",
            "response_time_seconds": "Temps de réponse (s)",
            "manual_status": "Validation humaine",
            "manual_comment": "Commentaire humain",
        },
        inplace=True,
    )

    report.to_csv(
        REPORT_CSV,
        index=False,
        encoding="utf-8-sig",
    )


def create_status_chart(dataframe: pd.DataFrame) -> None:
    """Crée un histogramme de répartition des statuts."""
    status_order = [
        "correcte",
        "partiellement correcte",
        "incorrecte",
        "erreur technique",
    ]

    counts = (
        dataframe["automatic_status"]
        .value_counts()
        .reindex(status_order, fill_value=0)
    )

    counts = counts[counts > 0]

    plt.figure(figsize=(9, 5))
    counts.plot(kind="bar")

    plt.title("Répartition des résultats de l'évaluation")
    plt.xlabel("Statut")
    plt.ylabel("Nombre de réponses")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()

    plt.savefig(STATUS_CHART, dpi=200)
    plt.close()


def create_response_time_chart(dataframe: pd.DataFrame) -> None:
    """Crée un graphique des temps de réponse par scénario."""
    valid_data = dataframe[
        dataframe["automatic_status"] != "erreur technique"
    ].copy()

    if valid_data.empty:
        print(
            "Aucun temps de réponse exploitable : "
            "le graphique des temps n'a pas été généré."
        )
        return

    valid_data["short_id"] = valid_data["id"].astype(str)

    plt.figure(figsize=(11, 6))

    plt.bar(
        valid_data["short_id"],
        valid_data["response_time_seconds"],
    )

    average_time = valid_data[
        "response_time_seconds"
    ].mean()

    plt.axhline(
        average_time,
        linestyle="--",
        label=f"Moyenne : {average_time:.2f} s",
    )

    plt.title("Temps de réponse du système RAG")
    plt.xlabel("Scénario d'évaluation")
    plt.ylabel("Temps de réponse (secondes)")
    plt.xticks(rotation=35, ha="right")
    plt.legend()
    plt.tight_layout()

    plt.savefig(RESPONSE_TIME_CHART, dpi=200)
    plt.close()


def create_global_metrics_chart(summary: dict) -> None:
    """Crée un graphique des principaux indicateurs globaux."""
    metric_names = [
        "Réponses correctes",
        "Réponses acceptables",
        "Couverture mots-clés",
        "Couverture sources",
    ]

    metric_values = [
        summary.get(
            "correct_rate",
            summary.get("automatic_success_rate", 0),
        ) * 100,
        summary.get(
            "acceptable_rate",
            summary.get("automatic_success_rate", 0),
        ) * 100,
        summary.get("average_keyword_score", 0) * 100,
        summary.get("source_coverage_rate", 0) * 100,
    ]

    plt.figure(figsize=(10, 6))
    bars = plt.bar(metric_names, metric_values)

    plt.title("Indicateurs globaux du système RAG")
    plt.ylabel("Score (%)")
    plt.ylim(0, 110)
    plt.xticks(rotation=20, ha="right")

    for bar, value in zip(bars, metric_values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value + 2,
            f"{value:.1f} %",
            ha="center",
        )

    plt.tight_layout()
    plt.savefig(METRICS_CHART, dpi=200)
    plt.close()


def display_summary(summary: dict) -> None:
    """Affiche les principaux indicateurs dans le terminal."""
    correct_rate = summary.get(
        "correct_rate",
        summary.get("automatic_success_rate", 0),
    )

    acceptable_rate = summary.get(
        "acceptable_rate",
        correct_rate,
    )

    print("\nRAPPORT D'ÉVALUATION")
    print("=" * 60)

    print(
        "Nombre total de cas : "
        f"{summary.get('total_cases', 0)}"
    )
    print(
        "Cas réellement évalués : "
        f"{summary.get('evaluated_cases', summary.get('total_cases', 0))}"
    )
    print(
        "Erreurs techniques : "
        f"{summary.get('technical_errors', 0)}"
    )
    print(
        "Réponses correctes : "
        f"{correct_rate * 100:.1f} %"
    )
    print(
        "Réponses acceptables : "
        f"{acceptable_rate * 100:.1f} %"
    )
    print(
        "Temps moyen : "
        f"{summary.get('average_response_time_seconds', 0):.2f} s"
    )
    print(
        "Nombre moyen de sources : "
        f"{summary.get('average_source_count', 0):.2f}"
    )


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    dataframe, summary = load_data()

    create_report_table(dataframe)
    create_status_chart(dataframe)
    create_response_time_chart(dataframe)
    create_global_metrics_chart(summary)
    display_summary(summary)

    print("\nFichiers générés :")
    print(f"- {REPORT_CSV}")
    print(f"- {STATUS_CHART}")
    print(f"- {RESPONSE_TIME_CHART}")
    print(f"- {METRICS_CHART}")


if __name__ == "__main__":
    main()