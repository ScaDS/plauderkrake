"""Command line entry point: find the configured LLM backends, then start Open WebUI."""

import argparse
import json
import os
from pathlib import Path

from owi_test.backends import DEFAULT_CONFIG_PATH, discover, load_config, resolve_backends


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="owi-test", description="Open WebUI with configurable OpenAI-compatible backends."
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

    from open_webui import app as open_webui_app

    print(f"Open WebUI: http://{args.host}:{args.port}")
    open_webui_app(["serve", "--host", args.host, "--port", str(args.port)])


if __name__ == "__main__":
    main()
