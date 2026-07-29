import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

PIPELINE_SCRIPTS = [
    BASE_DIR / "scripts" / "fetch_openagenda.py",
    BASE_DIR / "scripts" / "preprocess_events.py",
    BASE_DIR / "scripts" / "build_vectorstore.py",
]


def run_script(script_path: Path) -> None:
    """Exécute une étape du pipeline de construction de l'index."""
    print(f"\n{'=' * 60}")
    print(f"Exécution de {script_path.name}")
    print("=" * 60)

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR,
        check=True,
    )


def main() -> None:
    """Reconstruit complètement les données et l'index FAISS."""
    try:
        for script_path in PIPELINE_SCRIPTS:
            if not script_path.exists():
                raise FileNotFoundError(
                    f"Script introuvable : {script_path}"
                )

            run_script(script_path)

    except subprocess.CalledProcessError as error:
        print(
            "\nÉchec de la reconstruction de l'index. "
            f"Code de sortie : {error.returncode}"
        )
        raise SystemExit(error.returncode) from error

    except Exception as error:
        print(f"\nErreur : {error}")
        raise SystemExit(1) from error

    print("\nIndex vectoriel reconstruit avec succès.")


if __name__ == "__main__":
    main()