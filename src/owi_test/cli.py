"""Command line entry point: make sure Ollama runs, then start Open WebUI."""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import requests

DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"


def ollama_is_running(url: str) -> bool:
    try:
        return requests.get(f"{url}/api/version", timeout=2).ok
    except requests.RequestException:
        return False


def ensure_ollama(url: str, timeout: float = 30.0) -> None:
    """Start `ollama serve` in the background if the API is not reachable."""
    if ollama_is_running(url):
        return

    exe = shutil.which("ollama")
    if exe is None:
        sys.exit("Ollama is not running and the 'ollama' executable was not found on PATH.")

    print("Starting Ollama ...")
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    subprocess.Popen(
        [exe, "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=flags,
        start_new_session=sys.platform != "win32",
    )

    deadline = time.time() + timeout
    while time.time() < deadline:
        if ollama_is_running(url):
            return
        time.sleep(0.5)
    sys.exit(f"Ollama did not become reachable at {url} within {timeout:.0f} s.")


def list_models(url: str) -> list[str]:
    try:
        tags = requests.get(f"{url}/api/tags", timeout=5).json()
        return [m["name"] for m in tags.get("models", [])]
    except (requests.RequestException, ValueError):
        return []


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="owi-test", description="Open WebUI with a local Ollama backend."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Interface to bind the web UI to.")
    parser.add_argument("--port", type=int, default=8080, help="Port of the web UI.")
    parser.add_argument(
        "--ollama-url",
        default=os.environ.get("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL),
        help="URL of the Ollama API.",
    )
    parser.add_argument(
        "--data-dir",
        default=str(Path.home() / ".owi-test"),
        help="Where Open WebUI stores chats, users and settings.",
    )
    parser.add_argument(
        "--auth",
        action="store_true",
        help="Enable Open WebUI login (off by default for single-user local use). "
        "Only takes effect on a fresh data directory.",
    )
    args = parser.parse_args(argv)

    ensure_ollama(args.ollama_url)
    models = list_models(args.ollama_url)
    if models:
        print("Ollama models:", ", ".join(models))
    else:
        print("Ollama has no models yet. Pull one, e.g.:  ollama pull llama3.2")

    data_dir = Path(args.data_dir).expanduser()
    data_dir.mkdir(parents=True, exist_ok=True)

    # Open WebUI reads its configuration from environment variables at import
    # time, so set them before importing it.
    os.environ["OLLAMA_BASE_URL"] = args.ollama_url
    os.environ["ENABLE_OLLAMA_API"] = "True"
    os.environ["ENABLE_OPENAI_API"] = "False"
    os.environ["DATA_DIR"] = str(data_dir)
    os.environ["WEBUI_AUTH"] = "True" if args.auth else "False"

    from open_webui import app as open_webui_app

    print(f"Open WebUI: http://{args.host}:{args.port}")
    open_webui_app(["serve", "--host", args.host, "--port", str(args.port)])


if __name__ == "__main__":
    main()
