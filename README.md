# Plauderkrake

A local chat GUI: [Open WebUI](https://github.com/open-webui/open-webui) as the frontend, any number of OpenAI-compatible LLM servers (a local [Ollama](https://ollama.com), university and research LLM services, ...) as backends.

![](docs/images/teaser.png)

Note: This is academic research software for demonstration purposes. Do not use it in a productive environment.

## Requirements

- Python 3.11 or 3.12 (Open WebUI does not support other versions)
- At least one reachable backend, e.g. Ollama with a model pulled (`ollama pull llama3.2`), or an API key for one of the remote services

## Installation

### Installers

Every [release](../../releases) comes with installers that need no Python installation of your own:

- **Windows:** `Plauderkrake-<version>-Windows-x86_64.exe` adds `Plauderkrake` to the Start Menu.
- **macOS:** `Plauderkrake-<version>-MacOSX-<arm64|x86_64>.pkg` creates `Plauderkrake.app` and links it into `~/Applications`. The installer is not signed: right-click it and choose *Open*.
- **Linux:** `bash Plauderkrake-<version>-Linux-x86_64.sh` adds `Plauderkrake` to the desktop's application menu.

The installers download Open WebUI and its dependencies during installation, so they need an internet connection and take a few minutes. On Linux, environment variables holding API keys must be set in a file the desktop session reads (e.g. `~/.profile`) to reach plauderkrake when it is started from the menu.

The installers are built by [.github/workflows/installers.yml](.github/workflows/installers.yml) whenever a release is published; the release tag (e.g. `v0.2.0`) becomes the installer version.

### From source

```bash
conda create -n plauderkrake python=3.11
conda activate plauderkrake
pip install -e .
```

## Usage

```bash
plauderkrake
```

This opens Open WebUI in its own app window; closing the window stops `plauderkrake`. With `--no-window` only the server runs, and you open http://127.0.0.1:8080 in your browser instead.

On startup `plauderkrake` reads the backend list, asks every backend for its models and makes the models of all reachable backends available in Open WebUI. Each model id gets a prefix derived from its backend's name (e.g. `tud-ai.`), and each model is tagged with the backend's name. In the model list, models are shown with a short name: the prefix and the last part of the model id, e.g. `tud-ai:gemma-3-27b-it` for `tud-ai.google/gemma-3-27b-it`. If two models of a backend would get the same short name, both are shown with their full id, e.g. `tud-ai:meta/llama`. Backends that are unreachable or lack an API key are skipped. A local Ollama that is installed but not running is started.

When starting plauderkrake for the first time, you may see many available models. To shrink this list, it is recommended to go to `Settings -> Models`, disable all models (bottom top right) and then select a small list of models / providers you want to keep using. Also review this list from time to time in case new models are published. 

![](docs/images/config_models.png)

## Configuring backends

The backends are listed in `~/.plauderkrake.yml` (another file can be given with `--config`). If that file does not exist, it is created on the first start with this content:

```yaml
version: "0.1.0"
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
```

An `api_key` of the form `env:NAME` is read from the environment variable `NAME`, so keys need not be written into the file. To add a backend, add an entry to the `backends` list. `version` is the plauderkrake version that wrote the file, so files written by older versions can be recognized later; a file that is just a list of backends, without `version`, is still read. You can retrieve API keys for the different services like explained on these pages:
* [TUD:AI](https://llm.scads.ai/docs/usage/api/)
* [Kiara](https://kiara.sc.uni-leipzig.de/) (-> Settings -> Account -> API Key)
* [Blablador](https://sdlaml.pages.jsc.fz-juelich.de/ai/guides/blablador_api_access/)
* [Academic cloud](https://saia.gwdg.de/keys)

### Commercial providers

OpenAI, Google Gemini and OpenRouter also offer OpenAI-compatible interfaces. They are not part of the default list; to use them, add these entries to your `~/.plauderkrake.yml`:

```yaml
- name: OpenAI
  base_url: https://api.openai.com/v1
  api_key: "env:OPENAI_API_KEY"
- name: Gemini
  base_url: https://generativelanguage.googleapis.com/v1beta/openai
  api_key: "env:GEMINI_API_KEY"
- name: OpenRouter
  base_url: https://openrouter.ai/api/v1
  api_key: "env:OPENROUTER_API_KEY"
```

API keys for these services can be created here:
* [OpenAI](https://platform.openai.com/api-keys)
* [Gemini](https://aistudio.google.com/apikey)
* [Anthropic](https://console.anthropic.com/settings/keys)
* [OpenRouter](https://openrouter.ai/settings/keys)

Note that these services are billed per use, and that Anthropic's OpenAI-compatible interface is intended for testing and comparison; it does not support every Claude feature.

The backend file is applied on every start. For this, Open WebUI's persistent configuration is switched off: settings changed in its admin panel last only until the next start. Chats, users and per-user settings are kept.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--host` | `127.0.0.1` | Interface the web UI binds to |
| `--port` | `8080` | Port of the web UI |
| `--config` | `~/.plauderkrake.yml` | Backend list |
| `--data-dir` | `~/.plauderkrake` | Where chats and settings are stored |
| `--auth` | off | Enable login; only takes effect on a fresh data directory |
| `--no-window` | off | Run only the server, no app window; use a browser |

## Acknowledgements

Plauderkrake builds on the following open source projects. Many thanks to their authors and contributors.

### Runtime

| Project | Used for | License |
|---|---|---|
| [Open WebUI](https://github.com/open-webui/open-webui) | Chat frontend and server | [Open WebUI License](https://github.com/open-webui/open-webui/blob/main/LICENSE) (BSD-3-Clause with an additional branding clause) |
| [pywebview](https://github.com/r0x0r/pywebview) | App window | [BSD-3-Clause](https://github.com/r0x0r/pywebview/blob/master/LICENSE) |
| [PyYAML](https://github.com/yaml/pyyaml) | Reading the backend configuration | [MIT](https://github.com/yaml/pyyaml/blob/main/LICENSE) |
| [Requests](https://github.com/psf/requests) | Querying the backends for their models | [Apache-2.0](https://github.com/psf/requests/blob/main/LICENSE) |
| [Python](https://www.python.org) | Runtime, bundled in the installers | [PSF License](https://docs.python.org/3/license.html) |
| [Ollama](https://github.com/ollama/ollama) | Optional local LLM backend; started if installed | [MIT](https://github.com/ollama/ollama/blob/main/LICENSE) |

On Linux, the installer additionally installs `pywebview[pyside6]`, which brings [QtPy](https://github.com/spyder-ide/qtpy) ([MIT](https://github.com/spyder-ide/qtpy/blob/master/LICENSE.txt)), [PySide6 / Qt for Python](https://doc.qt.io/qtforpython-6/) ([LGPL-3.0](https://www.gnu.org/licenses/lgpl-3.0.html)) and [Qt](https://www.qt.io) ([LGPL-3.0](https://www.gnu.org/licenses/lgpl-3.0.html)), and the CPU build of [PyTorch](https://github.com/pytorch/pytorch) ([BSD-3-Clause](https://github.com/pytorch/pytorch/blob/main/LICENSE)) as a dependency of Open WebUI.

Open WebUI itself depends on many further open source packages, which are installed along with it; see [its dependency list](https://github.com/open-webui/open-webui/blob/main/pyproject.toml) for details.

### Build

| Project | Used for | License |
|---|---|---|
| [Hatchling](https://github.com/pypa/hatch) | Building the Python package | [MIT](https://github.com/pypa/hatch/blob/master/LICENSE.txt) |
| [constructor](https://github.com/conda/constructor) | Building the installers | [BSD-3-Clause](https://github.com/conda/constructor/blob/main/LICENSE) |
| [conda-forge](https://conda-forge.org) / [Miniforge](https://github.com/conda-forge/miniforge) | Python distribution in the installers and in CI | [BSD-3-Clause](https://github.com/conda-forge/miniforge/blob/main/LICENSE) |
| [setup-miniconda](https://github.com/conda-incubator/setup-miniconda) | Setting up conda in GitHub Actions | [MIT](https://github.com/conda-incubator/setup-miniconda/blob/main/LICENSE.txt) |

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. Note: Large parts of the code in this repository were vibe-coded using GitHub Copilot and Claude's Plugin in Visual Studio Code. When modifying code here, consider using a similar tool.