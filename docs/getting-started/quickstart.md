# Quick start

This guide takes you from a fresh checkout to the running local application.

## Requirements

- Windows, macOS, or Linux.
- Python 3.10 or newer.
- [uv](https://docs.astral.sh/uv/) installed.
- An internet connection for hosted AI providers, or a working local [Ollama](https://ollama.com/) installation.
- An API key for the hosted provider you choose. Ollama does not require a hosted API key.

## 1. Get the source

```bash
git clone https://github.com/mrhunsaker/Salient-features-for-CVI.git
cd Salient-features-for-CVI
```

## 2. Install project dependencies

```bash
uv sync
```

This installs the application runtime dependencies and the default development tools, including Zensical and the Catppuccin Zensical theme. No separate documentation-tool installation is required.

## 3. Create your local environment file

macOS / Linux:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` in a text editor and configure the provider you intend to use. See [Provider configuration](providers.md). Keep this file private: never commit it, paste it into an issue, or include it in a screenshot.

## 4. Start the application

```bash
uv run serve --open
```

The local application is served at [http://127.0.0.1:8765](http://127.0.0.1:8765). The `--open` option opens the default browser. Stop the server with Ctrl+C.

To use a different port:

```bash
uv run serve --open --port 9000
```

## 5. Generate your first ZIP

1. Select an object from the dictionary.
2. Choose a provider marked as configured.
3. Select **Generate images and download ZIP**.
4. Wait for the provider to generate one SVG for each dictionary feature.
5. Open the downloaded ZIP and inspect each SVG and PNG.
6. Review the variants together. Do not assume that separate model calls produced identical object geometry.

A typical archive contains:

```text
salient-features-cat.zip
├── cat/
│   ├── 01-cat-ears.svg
│   ├── 01-cat-ears.png
│   ├── 02-cat-whiskers.svg
│   ├── 02-cat-whiskers.png
│   ├── 03-cat-tail.svg
│   └── 03-cat-tail.png
└── manifest.json
```

Exact filenames follow the selected dictionary entry and its feature identifiers.

## Review dictionary candidates

Use **Add new item to dictionary** to submit an object and its candidate feature descriptions. The new record is searchable immediately, but it is not eligible for image generation.

Open **Review dictionary candidates** to select an item awaiting review. Inspect the object description and each feature against the actual image. Edit the feature name and description so they describe visible, discriminative details. Mark a feature as visual-only only when the description refers to something directly visible in the depiction. Set each feature decision to **Approve** or **Reject**; leave it **Pending** while work remains.

To approve an object for generation, resolve every feature and approve two or three features that are all marked visual-only. Rejected features remain in the dictionary record but are excluded from generation. Rejecting the object retains its record and provenance but removes it from the pending review queue. The application will not generate images from an unreviewed or rejected object.

## 6. Preview the documentation

```bash
uv run zensical serve
```

Open the local address printed by Zensical. Build a static site with:

```bash
uv run zensical build
```

The generated site is written to `site/`.

## Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| Provider shows as not configured | Missing key or unavailable Ollama server | Check the relevant `.env` variable; for Ollama, check that its service is running |
| Hosted request returns 401/403 | Invalid key, account permission, or billing restriction | Verify the key in the provider's own dashboard |
| Model not found | Configured model identifier is unavailable | Check the provider's model catalogue or pull the Ollama model |
| Generation takes a long time | Model latency, CPU inference, or large output | Try a smaller model, especially on CPU-only systems |
| SVG validation fails | Model returned incomplete XML, text labels, or no required highlight | Retry or choose a model with stronger code-generation behavior |
| PNG conversion fails | Invalid or unsupported SVG content | Inspect the error and report a reproducible example without secrets |

For deeper details, see [Architecture](../architecture/overview.md), [Generation pipeline](../architecture/generation-pipeline.md), and [Security](../architecture/security.md).
