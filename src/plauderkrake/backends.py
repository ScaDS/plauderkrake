"""Load the list of OpenAI-compatible backends and query their models."""

import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

import requests
import yaml

from plauderkrake import __version__

DEFAULT_CONFIG_PATH = Path.home() / ".plauderkrake.yml"

# `version` records which plauderkrake wrote the file, so files written by older
# versions can be recognized later (e.g. when the default backends change).
DEFAULT_CONFIG = f"""\
version: "{__version__}"
backends:
- name: ollama
  base_url: http://localhost:11434/v1
  api_key: none
- name: "TUD:AI"
  base_url: https://llm.scads.ai/v1
  api_key: "env:SCADSAI_API_KEY"
- name: "Kiara (UL)"
  base_url: https://kiara.sc.uni-leipzig.de/api
  api_key: "env:KIARA_API_KEY"
- name: "Blablador (Helmholtz)"
  base_url: https://api.blablador.fz-juelich.de/v1/
  api_key: "env:BLABLADOR_API_KEY"
- name: "Academic Cloud (KISSKI/GWDG)"
  base_url: https://chat-ai.academiccloud.de/v1
  api_key: "env:KISSKI_API_KEY"
"""

ENV_PREFIX = "env:"
OLLAMA_PORT = 11434


@dataclass
class Backend:
    name: str
    base_url: str
    api_key: str
    models: list[str] = field(default_factory=list)

    @property
    def prefix(self) -> str:
        """Short id that keeps model ids of different backends apart."""
        return re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-") or "backend"


def load_config(path: Path) -> list[dict]:
    """Read the backend list from `path`; if it does not exist, write the default there first."""
    if path.is_file():
        print(f"Backends: {path}")
        text = path.read_text(encoding="utf-8")
    else:
        text = DEFAULT_CONFIG
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"Backends: {path} (created with the defaults)")
        except OSError as error:
            print(f"Backends: built-in default (could not write {path}: {error})")

    data = yaml.safe_load(text) or []
    # Files without a version field are a plain list of backends.
    entries = (data.get("backends") or []) if isinstance(data, dict) else data
    if not isinstance(entries, list):
        sys.exit(f"{path}: expected a list of backends.")
    return entries


def resolve_backends(entries: list[dict]) -> list[Backend]:
    """Validate entries and resolve `env:` api keys; skip unusable entries."""
    backends = []
    for i, entry in enumerate(entries):
        if not isinstance(entry, dict) or not entry.get("base_url"):
            print(f"  skipping entry {i + 1}: needs at least a base_url")
            continue
        name = str(entry.get("name") or entry["base_url"])
        api_key = str(entry.get("api_key") or "")
        if api_key.startswith(ENV_PREFIX):
            var = api_key[len(ENV_PREFIX):].strip()
            api_key = os.environ.get(var, "")
            if not api_key:
                print(f"  {name}: skipped, environment variable {var} is not set")
                continue
        base_url = str(entry["base_url"]).strip().rstrip("/")
        backends.append(Backend(name=name, base_url=base_url, api_key=api_key))
    return backends


def fetch_models(backend: Backend, timeout: float = 10.0, quiet: bool = False) -> list[str] | None:
    """Return the model ids the backend offers, or None if it is unreachable."""
    headers = {"Authorization": f"Bearer {backend.api_key}"} if backend.api_key else {}
    try:
        response = requests.get(f"{backend.base_url}/models", headers=headers, timeout=timeout)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        if not quiet:
            print(f"  {backend.name}: unreachable ({error.__class__.__name__})")
        return None
    items = data.get("data", []) if isinstance(data, dict) else data
    return sorted(m["id"] for m in items if isinstance(m, dict) and m.get("id"))


def is_local_ollama(backend: Backend) -> bool:
    url = urlparse(backend.base_url)
    return url.hostname in ("localhost", "127.0.0.1", "::1") and url.port == OLLAMA_PORT


def start_ollama(backend: Backend, timeout: float = 30.0) -> None:
    """Start `ollama serve` in the background and wait until it answers."""
    exe = shutil.which("ollama")
    if exe is None:
        return
    print("  starting Ollama ...")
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
        try:
            if requests.get(f"{backend.base_url}/models", timeout=2).ok:
                return
        except requests.RequestException:
            pass
        time.sleep(0.5)


def discover(backends: list[Backend]) -> list[Backend]:
    """Query all backends in parallel; return the reachable ones with their models."""
    for backend in backends:
        # A local Ollama that is installed but not running gets started.
        if is_local_ollama(backend) and fetch_models(backend, timeout=2, quiet=True) is None:
            start_ollama(backend)

    with ThreadPoolExecutor(max_workers=max(1, len(backends))) as pool:
        results = list(pool.map(fetch_models, backends))

    available = []
    for backend, models in zip(backends, results):
        if models is None:
            continue
        backend.models = models
        # filter out models with spaces in their names, because OpenWebUI does not support them
        backend.models = [m for m in backend.models if " " not in str(m)]
        print(f"  {backend.name}: {len(models)} model(s)")
        available.append(backend)


    return available
