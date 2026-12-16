# Salient Features Studio for CVI

An accessible, local-first visual teaching tool for creating high-contrast, one-feature-at-a-time object stimulus images. The browser interface is JavaScript; a local Python server keeps API credentials private, calls the selected model provider, converts SVG artwork to PNG, and returns a ZIP archive.

## Run with uv

Install [uv](https://docs.astral.sh/uv/) and Python 3.10 or newer. Copy the example environment file and add one or more provider credentials:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and populate the API key for the provider(s) you want to use. Then launch:

```bash
uv run serve --open
```

The first `uv run` resolves and installs the dependencies from `pyproject.toml`. The app starts at `http://127.0.0.1:8765`. Stop it with Ctrl+C. To use another port, run `uv run serve --open --port 9000`.

## Provider configuration

The app supports five provider choices:

| App option | Environment variable | API behavior |
|---|---|---|
| ChatGPT / OpenAI | `OPENAI_API_KEY` (or `CHATGPT_API_KEY`) | OpenAI chat completions; model returns SVG markup |
| OpenRouter | `OPENROUTER_API_KEY` | OpenRouter chat completions; model returns SVG markup |
| Claude | `ANTHROPIC_API_KEY` (or `CLAUDE_API_KEY`) | Anthropic Messages API; model returns SVG markup |
| Gemini | `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) | Gemini generateContent API; model returns SVG markup |
| Ollama | No API key by default | Local Ollama `/api/chat` endpoint |

Model names and the Ollama endpoint can be customized in `.env`; see [`.env.example`](.env.example). The ChatGPT option requires an **OpenAI API key**. A ChatGPT web subscription is not an API key and does not include API usage. Provider API calls may incur charges according to the provider's pricing and account settings.

Claude and the other text-capable model endpoints do not all expose a common native image-generation API. To keep the workflow provider-independent, this implementation asks each model to produce self-contained SVG artwork, then renders the SVG to PNG locally with CairoSVG. This is image creation through model-generated vector artwork, not a call to each provider's proprietary image-generation model. Ollama requires a locally installed model capable of following detailed SVG instructions.

API keys are loaded by the Python server from the local `.env` file. They are never sent to the browser. The server binds to `127.0.0.1` only; do not expose it to an untrusted network without adding authentication and appropriate security controls.

## Generate a feature-image ZIP

1. Choose an object from the built-in dictionary.
2. Select a configured provider in the **Generate feature images** section.
3. Click **Generate images and download ZIP**.
4. The server reads the object's two or three visual-only features and sends one generation request per feature using `prompts/generate_image.json`.
5. The model creates one image variant with only that feature outlined in thick red.
6. The browser downloads a ZIP containing one SVG and one 2000 × 1400 PNG per feature, organized in an object folder, plus a `manifest.json`.

The variants are intended to keep the same object pose, scale, palette, and composition while changing only the highlighted feature. Because each variant is generated independently, models may still introduce small visual differences; review the set before using it instructionally. Each generation makes 2–3 model calls, depending on the dictionary entry.

## Files and prompts

- `data/salient_features_dictionary.json` stores the dictionary metadata, teaching constraints, provenance, review requirements, and starter examples.
- `prompts/generate_stimuli.json` defines controlled generation of future object-list entries.
- `prompts/generate_image.json` defines the SVG stimulus-generation prompt, visual constraints, and output requirements.
- `.env.example` documents supported provider keys and model settings. Copy it to `.env`; never commit the real `.env` file.

## Teaching and feature-selection guardrails

A salient feature is a defining visual element that helps distinguish a target. Prefer familiar objects and a small set of clear visual details. Include visible shape, contour, parts, arrangement, or a genuinely discriminative visible pattern. Exclude function, purpose, sound, touch, smell, taste, and contextual clues. Do not assume a feature set is universal: select details that are visible in the chosen image and useful for the individual learner. Educator review is required.

The [PCVIS article, *Salient Features and Comparative Thought*](https://pcvis.vision/educators-and-therapists/salient-features-and-comparative-thought/) provides additional teaching context.

### Source provenance limitation

The supplied [Salient Features Collaborative site](https://cvicollaborative.wixsite.com/salientfeatures) exposes its introduction and About page through text extraction, but the interactive dictionary entries were not available to extract. The JSON explicitly records partial extraction status. It includes source-linked cat/elephant examples and related PCVIS article details alongside app-authored starter records; it is not a claimed verbatim or complete copy of the interactive Wix dictionary.

## Windows executable (PyInstaller)

Build on Windows:

```powershell
uv sync
uv pip install pyinstaller
uv run pyinstaller --clean --noconfirm SalientFeatures.spec
```

The executable is created at `dist/SalientFeaturesStudio.exe`. Copy your configured `.env` file into the same directory as the executable; do not package secrets into the executable or commit them to source control. The executable includes the static app, dictionary, generation prompt, and Python dependencies.

## Current limitations and review

- The current dictionary extraction is partial; verify entries and feature wording against an accessible export of the source dictionary.
- Generated variants are model-created SVG illustrations, not photorealistic outputs. Consistency between separate feature calls is requested but cannot be guaranteed.
- SVG validation removes active content and external references before rendering, but every generated image should still be reviewed by an educator.
- Runtime browser testing, screen-reader/magnifier testing, provider-account testing, and a Windows PyInstaller build remain to be completed on target systems.
