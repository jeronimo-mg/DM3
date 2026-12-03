import sys
from pathlib import Path


def get_bundle_dir() -> Path:
    """
    Diretorio onde ficam os recursos somente-leitura empacotados
    (frontend/dist, contexts, PDFs de regras).
    No executavel PyInstaller (--onefile), aponta para sys._MEIPASS.
    Em desenvolvimento, aponta para a raiz do repositorio.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def get_data_dir() -> Path:
    """
    Diretorio gravavel ao lado do executavel (ou raiz do repo em dev)
    para .env, .pdf_cache.json, generated_maps/ e logs.
    """
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def get_frontend_dist_dir() -> Path:
    return get_bundle_dir() / "frontend" / "dist"


def get_contexts_dir() -> Path:
    return get_bundle_dir() / "contexts"


def get_pdf_path(filename: str) -> Path:
    return get_bundle_dir() / filename


def get_maps_dir() -> Path:
    maps_dir = get_data_dir() / "generated_maps"
    maps_dir.mkdir(parents=True, exist_ok=True)
    return maps_dir


def get_env_path() -> Path:
    return get_data_dir() / ".env"


def get_pdf_cache_path() -> Path:
    return get_data_dir() / ".pdf_cache.json"
