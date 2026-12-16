# Development setup

## Prerequisites

- Python 3.10 or newer.
- uv.
- Git.
- Optional: Ollama and a model for local provider testing.
- A hosted provider credential only if testing that hosted adapter.

## Install

```bash
git clone https://github.com/mrhunsaker/Salient-features-for-CVI.git
cd Salient-features-for-CVI
uv sync
```

The default development dependency group includes Zensical, Catppuccin Zensical, and MkDocs compatibility tooling.

## Run the application

```bash
uv run serve --open
```

## Run documentation locally

```bash
uv run zensical serve
```

Build:

```bash
uv run zensical build
```

## Suggested validation before a pull request

```bash
python -m json.tool data/salient_features_dictionary.json > /dev/null
python -m json.tool prompts/generate_image.json > /dev/null
python -m json.tool prompts/generate_stimuli.json > /dev/null
uv run zensical build
```

If a test suite is added, run it with `uv run pytest`. Do not claim provider integration tests passed unless a real provider request was made.

## Code map

- `salient_app/server.py`: local HTTP server and API routes.
- `salient_app/generation.py`: provider calls, prompt construction, SVG processing, rasterization, and ZIP packaging.
- `salient_app/static/`: browser application.
- `data/`: curated dictionary data.
- `prompts/`: generation templates.

## Development principles

- Keep API keys on the server side.
- Do not accept arbitrary provider URLs from browser input.
- Treat model output as untrusted.
- Keep feature descriptions visual and observable.
- Record provenance and uncertainty in dictionary data.
- Preserve accessible interaction patterns and test with assistive technology.
- Document untested assumptions explicitly.
