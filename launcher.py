import asyncio
import socket
import sys
import threading
import time
import urllib.request

import uvicorn
import webview

from backend.main import app, llm_client
from backend.paths import get_data_dir, get_env_path


def _setup_logging():
    if getattr(sys, "frozen", False) or sys.stdout is None or sys.stderr is None:
        log_path = get_data_dir() / "dm3.log"
        log_file = open(log_path, "a", encoding="utf-8", buffering=1)
        sys.stdout = log_file
        sys.stderr = log_file


def _ensure_env_file():
    env_path = get_env_path()
    if not env_path.exists():
        env_path.write_text(
            "# Cole sua chave da API do Google Gemini abaixo:\n"
            "GEMINI_API_KEY=\n",
            encoding="utf-8",
        )


def _find_free_port(preferred: int = 8000) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for_server(url: str, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=1.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.15)
    return False


def main():
    _setup_logging()

    if sys.platform == "win32":
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        except Exception:
            pass

    _ensure_env_file()
    port = _find_free_port(8000)
    base_url = f"http://127.0.0.1:{port}"

    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="info",
        loop="asyncio",
        log_config=None,
    )
    server = uvicorn.Server(config)

    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()

    # Pre-upload dos PDFs em segundo plano para nao travar a primeira mensagem
    threading.Thread(target=llm_client.warmup_rulebooks, daemon=True).start()

    _wait_for_server(base_url, timeout=20.0)

    webview.create_window(
        "DM3 — Mestre de D&D 5e",
        base_url,
        width=1280,
        height=840,
        min_size=(960, 640),
        text_select=True,
    )
    webview.start()

    server.should_exit = True


if __name__ == "__main__":
    main()
