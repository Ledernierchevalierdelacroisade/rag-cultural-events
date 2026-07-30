from pathlib import Path


def test_data_directory_exists():
    assert Path("data").is_dir()


def test_faiss_index_exists():
    index_directory = Path("data/faiss_index")

    assert index_directory.is_dir()
    assert any(index_directory.iterdir())


def test_env_example_exists():
    assert Path(".env.example").is_file()


def test_requirements_exists():
    assert Path("requirements.txt").is_file()


def test_readme_exists():
    assert Path("README.md").is_file()


def test_dockerfile_exists():
    assert Path("Dockerfile").is_file()