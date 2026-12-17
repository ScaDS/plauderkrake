# owi-test

A local chat GUI: [Open WebUI](https://github.com/open-webui/open-webui) as the frontend, a local [Ollama](https://ollama.com) installation as the LLM backend.

## Requirements

- Python 3.11 or 3.12 (Open WebUI does not support other versions)
- Ollama installed and at least one model pulled, e.g. `ollama pull llama3.2`

## Installation

```bash
conda create -n owi-test python=3.11
conda activate owi-test
pip install -e .
```

## Usage

```bash
owi-test
```

Then open http://127.0.0.1:8080 in your browser. If Ollama is not running yet, `owi-test` starts it.

Options:

| Option | Default | Meaning |
|---|---|---|
| `--host` | `127.0.0.1` | Interface the web UI binds to |
| `--port` | `8080` | Port of the web UI |
| `--ollama-url` | `http://127.0.0.1:11434` | Ollama API URL (or env var `OLLAMA_BASE_URL`) |
| `--data-dir` | `~/.owi-test` | Where chats and settings are stored |
| `--auth` | off | Enable login; only takes effect on a fresh data directory |
