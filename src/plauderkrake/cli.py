"""Command line entry point: find the configured LLM backends, then start Open WebUI."""

import argparse
import importlib.abc
import importlib.util
import json
import os
import sys
import threading
import time
from collections import Counter
from pathlib import Path

import requests

from plauderkrake.backends import DEFAULT_CONFIG_PATH, discover, load_config, resolve_backends


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="plauderkrake", description="Open WebUI with configurable OpenAI-compatible backends."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Interface to bind the web UI to.")
    parser.add_argument("--port", type=int, default=8080, help="Port of the web UI.")
    parser.add_argument(
        "--config",
        default=str(DEFAULT_CONFIG_PATH),
        help="YAML file listing the backends (default: %(default)s).",
    )
    parser.add_argument(
        "--data-dir",
        default=str(Path.home() / ".plauderkrake"),
        help="Where Open WebUI stores chats, users and settings.",
    )
    parser.add_argument(
        "--auth",
        action="store_true",
        help="Enable Open WebUI login (off by default for single-user local use). "
        "Only takes effect on a fresh data directory.",
    )
    parser.add_argument(
        "--no-window",
        action="store_true",
        help="Only run the server, without opening an app window; use a browser instead.",
    )
    args = parser.parse_args(argv)

    entries = load_config(Path(args.config).expanduser())
    backends = discover(resolve_backends(entries))
    if not backends:
        print("No backend is reachable; Open WebUI will start without models.")

    # Each connection gets a unique prefix so equal model ids on different
    # servers stay apart, and a tag with the backend's name for filtering.
    configs, used = {}, set()
    for idx, backend in enumerate(backends):
        prefix, n = backend.prefix, 2
        while prefix in used:
            prefix, n = f"{backend.prefix}-{n}", n + 1
        used.add(prefix)
        configs[str(idx)] = {
            "enable": True,
            "prefix_id": prefix,
            "tags": [{"name": backend.name}],
            "model_ids": backend.models,
        }

    install_display_names(display_names(backends, configs))

    data_dir = Path(args.data_dir).expanduser()
    data_dir.mkdir(parents=True, exist_ok=True)

    # Open WebUI reads its configuration from environment variables at import
    # time, so set them before importing it. Persistent config is off so the
    # backend file, not a copy stored in the database, decides on every start.
    os.environ["ENABLE_PERSISTENT_CONFIG"] = "False"
    os.environ["ENABLE_OLLAMA_API"] = "False"
    os.environ["ENABLE_OPENAI_API"] = "True" if backends else "False"
    os.environ["OPENAI_API_BASE_URLS"] = ";".join(b.base_url for b in backends)
    os.environ["OPENAI_API_KEYS"] = ";".join(b.api_key for b in backends)
    os.environ["OPENAI_API_CONFIGS"] = json.dumps(configs)
    os.environ["DATA_DIR"] = str(data_dir)
    os.environ["WEBUI_AUTH"] = "True" if args.auth else "False"

    from open_webui import serve

    if args.no_window:
        print(f"Open WebUI: http://{args.host}:{args.port}")
        serve(host=args.host, port=args.port)
    else:
        run_in_window(serve, args.host, args.port)


def display_names(backends: list, configs: dict) -> dict[str, str]:
    """Map Open WebUI model ids ("prefix.vendor/model") to short names ("prefix:model").

    Where two models of a backend would get the same short name, both keep
    their full model id after the prefix.
    """
    names = {}
    for idx, backend in enumerate(backends):
        prefix = configs[str(idx)]["prefix_id"]
        short = {m: m.rsplit("/", 1)[-1] for m in backend.models}
        counts = Counter(short.values())
        for model in backend.models:
            label = short[model] if counts[short[model]] == 1 else model
            names[f"{prefix}.{model}"] = f"{prefix}:{label}"
    return names


def install_display_names(names: dict[str, str]) -> None:
    """Make Open WebUI show `names` instead of the model ids.

    Open WebUI has no setting for this, so its function that collects the
    model lists of the backends gets wrapped. The wrapping happens when Open
    WebUI imports that module itself: importing it earlier would read its
    environment before `serve()` has set the secret key. Only the display
    name changes; model ids, and with them chats and settings, stay the same.
    """
    module_name = "open_webui.routers.openai"

    def patch(module) -> None:
        original = getattr(module, "get_all_models_responses", None)
        if original is None:
            print("Model names: not shortened (unsupported Open WebUI version)")
            return

        async def get_all_models_responses(*args, **kwargs):
            responses = await original(*args, **kwargs)
            for response in responses:
                items = response if isinstance(response, list) else (response or {}).get("data")
                for model in items if isinstance(items, list) else []:
                    if isinstance(model, dict) and model.get("id") in names:
                        model["name"] = names[model["id"]]
            return responses

        module.get_all_models_responses = get_all_models_responses

    class Finder(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path, target=None):
            if fullname != module_name:
                return None
            sys.meta_path.remove(self)
            spec = importlib.util.find_spec(fullname)
            if spec is None or spec.loader is None:
                return spec
            exec_module = spec.loader.exec_module

            def exec_and_patch(module):
                exec_module(module)
                patch(module)

            spec.loader.exec_module = exec_and_patch
            return spec

    sys.meta_path.insert(0, Finder())


def run_in_window(serve, host: str, port: int) -> None:
    """Run the server in a background thread and show it in a native window.

    Closing the window ends the program, and with it the server.
    """
    # On Linux the Qt backend should use PySide6 (LGPL), not PyQt (GPL),
    # even if PyQt happens to be installed too.
    os.environ.setdefault("QT_API", "pyside6")
    import webview

    # A wildcard bind address is reachable locally via the loopback address.
    local_host = "127.0.0.1" if host in ("0.0.0.0", "::", "") else host
    url = f"http://{local_host}:{port}"

    server = threading.Thread(target=serve, kwargs={"host": host, "port": port}, daemon=True)
    server.start()

    window = webview.create_window(
        "Plauderkrake", html=LOADING_HTML, width=1280, height=860, min_size=(600, 400)
    )

    def load_when_ready() -> None:
        # Open WebUI needs a while to start (database migrations, imports).
        while server.is_alive():
            try:
                if requests.get(f"{url}/health", timeout=2).ok:
                    window.load_url(url)
                    return
            except requests.RequestException:
                pass
            time.sleep(0.5)
        window.load_html("<h3 style='font-family:sans-serif'>Open WebUI failed to start; "
                         "see the console output.</h3>")

    # private_mode=False keeps cookies and local storage between starts, so
    # Open WebUI's per-browser settings (theme, etc.) persist like in a browser.
    if sys.platform == "win32":
        # Without an own app id, Windows groups the window under python.exe
        # and shows Python's icon in the taskbar instead of the window's.
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("plauderkrake")
    webview.start(load_when_ready, private_mode=False, icon=str(ICON_PATH))
    # Leave without waiting for the server thread; the window is gone.
    os._exit(0)


ICON_PATH = Path(__file__).parent / "assets" / "icon.ico"

LOADING_HTML = """<!DOCTYPE html>
<html><body style="margin:0;height:100vh;display:flex;align-items:center;
justify-content:center;font-family:sans-serif;color:#666;background:#fff">
Starting Open WebUI&hellip;</body></html>"""


if __name__ == "__main__":
    main()
