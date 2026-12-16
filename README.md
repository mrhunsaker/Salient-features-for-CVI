# Salient Features Studio for CVI

[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://docs.astral.sh/uv/)
[![Docs](https://img.shields.io/badge/docs-Zensical%20%2B%20Catppuccin-CBA6F7?logo=materialformkdocs&logoColor=white)](https://mrhunsaker.github.io/Salient-features-for-CVI/)
[![Docs build](https://img.shields.io/github/actions/workflow/status/mrhunsaker/Salient-features-for-CVI/docs.yml?branch=main&label=docs%20build)](https://github.com/mrhunsaker/Salient-features-for-CVI/actions/workflows/docs.yml)
[![Issues](https://img.shields.io/github/issues/mrhunsaker/Salient-features-for-CVI)](https://github.com/mrhunsaker/Salient-features-for-CVI/issues)
[![Pull requests](https://img.shields.io/github/issues-pr/mrhunsaker/Salient-features-for-CVI)](https://github.com/mrhunsaker/Salient-features-for-CVI/pulls)
[![Last commit](https://img.shields.io/github/last-commit/mrhunsaker/Salient-features-for-CVI)](https://github.com/mrhunsaker/Salient-features-for-CVI/commits/main)
[![Repo size](https://img.shields.io/github/repo-size/mrhunsaker/Salient-features-for-CVI)](https://github.com/mrhunsaker/Salient-features-for-CVI)

A local-first visual teaching tool for creating high-contrast, one-feature-at-a-time object stimuli for learners with cortical/cerebral visual impairment (CVI). Select a dictionary object, choose an AI provider, generate one illustration per visual feature, and download SVG and PNG variants in a ZIP archive.

> **Educational review is required.** Generated illustrations and feature descriptions are drafts for educator review. They are not assessments, diagnoses, or universal prescriptions. Feature selection must be individualized to the learner, the image, and the instructional goal.

## Contents

- [What the app does](#what-the-app-does)
- [Quick start](#quick-start)
- [Configure a provider](#configure-a-provider)
- [Generate and review stimuli](#generate-and-review-stimuli)
- [How the pipeline works](#how-the-pipeline-works)
- [Salient-feature selection logic](#salient-feature-selection-logic)
- [Documentation site](#documentation-site)
- [Dictionary and provenance](#dictionary-and-provenance)\n- [Local database and dictionary management](#local-database-and-dictionary-management)
- [Repository map](#repository-map)
- [Security and privacy](#security-and-privacy)
- [Packaging for Windows](#packaging-for-windows)
- [Known limitations](#known-limitations)
- [Contributing and support](#contributing-and-support)

## What the app does

The application provides a browser-based interface backed by a Python server on the local computer.

- Select an object from a structured dictionary.
- Choose one of five provider routes: OpenAI, OpenRouter, Anthropic Claude, Google Gemini, or local Ollama.
- Generate one image variant for each of the object's two or three visual-only feature records.
- Ask the model for a self-contained SVG with a thick red outline around the selected feature.
- Validate and sanitize the SVG, render a 2000 × 1400 PNG locally, and package both formats with a JSON manifest.
- View a live, provider-neutral activity log showing each request, model, feature, prompt size, provider response, and failure.
- Inspect the exact prompt text submitted for each feature.
- Download the complete set as a ZIP file.

**Important implementation detail:** the shared provider pipeline asks text-capable models to write SVG markup. It does not call each provider's proprietary/native image-generation endpoint. CairoSVG performs SVG-to-PNG conversion locally. This approach provides a common workflow across hosted text models and Ollama, but generated vector illustrations are generally simplified rather than photorealistic.

## Quick start

### Requirements

- Python 3.10 or newer.
- [uv](https://docs.astral.sh/uv/) installed.
- A hosted provider API key, or a local Ollama installation and pulled model.
- Internet access for hosted provider requests.

### 1. Clone the repository

```bash
git clone https://github.com/mrhunsaker/Salient-features-for-CVI.git
cd Salient-features-for-CVI
```

### 2. Install everything

```bash
uv sync
```

The normal `uv sync` installs the default development dependency group, including Zensical, Catppuccin Zensical, MkDocs compatibility tooling, and the application runtime dependencies. No separate documentation installation command is required.

### 3. Create the local environment file

macOS / Linux:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and add the credential for the provider you choose. Keep the real `.env` file private and out of version control.

### 4. Launch the app

```bash
uv run serve --open
```

The app runs at [http://127.0.0.1:8765](http://127.0.0.1:8765). Stop it with Ctrl+C. A different port can be selected with `uv run serve --open --port 9000`.

See the [complete quick-start guide](docs/getting-started/quickstart.md) for troubleshooting and output details.

## Configure a provider

The user chooses which provider to configure. Populate only the relevant variable(s) in `.env`.

| Provider | Credential variable | Default model | Notes |
|---|---|---|---|
| ChatGPT / OpenAI | `OPENAI_API_KEY` or `CHATGPT_API_KEY` | `gpt-4.1` | Requires an OpenAI API key; a ChatGPT web subscription is not an API key |
| OpenRouter | `OPENROUTER_API_KEY` | `openai/gpt-4.1` | Uses an OpenAI-compatible chat endpoint |
| Claude | `ANTHROPIC_API_KEY` or `CLAUDE_API_KEY` | `claude-sonnet-4-5` | Uses Anthropic Messages API |
| Gemini | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | `gemini-2.5-pro` | Uses Gemini generateContent |
| Ollama | None by default | `qwen2.5:14b` | Requires a running local Ollama service and a pulled model |

Optional model and endpoint overrides are documented in [`.env.example`](.env.example). For CPU-only Ollama use, candidate SVG/code models include `qwen2.5-coder:7b`, `qwen3:8b`, `gemma3:4b`, and `qwen2.5-coder:14b`. These are candidates to benchmark, not guaranteed image-quality rankings. CPU generation may be slow; memory requirements vary with quantization and context length.

Hosted API calls may incur charges according to the provider's account and pricing. The application does not supply credentials or include API usage.

## Generate and review stimuli

1. Select an object from the dictionary.
2. Select a provider shown as configured.
3. Choose **Generate images and download ZIP**.
4. Wait for one model request per visual feature.
5. Extract the downloaded archive.
6. Compare the feature variants side by side.
7. Review the highlighted feature, object identity, contrast, and consistency before instructional use.

Each feature request is independent. The prompt asks the model to preserve pose, scale, palette, and composition across variants, but the app does not currently lock a shared base image. Small or substantial visual differences can occur.

A ZIP includes one SVG and one PNG per feature plus `manifest.json`. The SVG is the editable vector source; the PNG is rendered locally at 2000 × 1400 pixels.

## How the pipeline works

```mermaid
flowchart TD
    A[Educator selects object and provider] --> B[Browser requests dictionary and provider status]
    B --> C[POST object ID and provider ID]
    C --> D[Server starts background generation job]
    D --> E[Validate approved dictionary entry]
    E --> F{2–3 approved visual_only features?}
    F -->|No| X[Mark job failed]
    F -->|Yes| G[Build one prompt per feature]
    G --> H[Log request initiated and exact prompt]
    H --> I[Selected provider returns SVG text]
    I --> J[Log provider response received]
    J --> K[Parse and sanitize SVG]
    K --> L{Valid SVG and required red highlight?}
    L -->|No| X
    L -->|Yes| M[Render PNG with CairoSVG]
    M --> N[Add SVG, PNG, and manifest to ZIP]
    N --> O[Browser polls job events and downloads ZIP]
```

The server reads provider credentials from `.env`; browser JavaScript never receives the secret values. Generation runs as a background job so the browser can poll its progress while the provider is working. The activity log records a request-start event before the network call and a response-received event only after a valid provider response is parsed; failed calls are reported separately. The full prompt is available in the activity log for inspection. See [architecture and pipeline documentation](docs/architecture/overview.md) for the component map, API, validation decisions, and current limitations.

## Salient-feature selection logic

A salient feature is a visible, distinguishing element that can help a learner notice, compare, discriminate, or recognize a target. Candidate features should be directly visible in the selected image and useful for the learner's instructional purpose.

**Include:** visible shape, contour, parts, spatial arrangement, distinctive pattern, and stable discriminative color when justified.

**Exclude:** function or use, sound, touch-only texture, smell, taste, inferred purpose, stereotypes, and contextual clues.

The guiding rule is to select the smallest useful set of clear, consistently visible, discriminative features for the individual learner and the particular image. The app currently requires two or three visual-only feature records per entry for generation. This is a software constraint, not a universal educational rule. Do not invent a third feature when only two are appropriate.

See [Salient visual features](docs/concepts/salient-features.md) for a detailed decision flowchart, operational questions, examples, and educator-review safeguards.

## Documentation site

The browser application uses the **Catppuccin Mocha** dark palette. The documentation site separately uses [Zensical](https://zensical.org/) with the [Catppuccin Zensical](https://pypi.org/project/catppuccin-zensical/) theme. Documentation uses a conventional MkDocs-compatible `docs/` layout and a `mkdocs.yml` compatibility configuration alongside `zensical.toml`.

Because the documentation tools are declared in the default development dependency group, setup is simply:

```bash
uv sync
uv run zensical serve
```

Build the static site:

```bash
uv run zensical build
```

The site output is written to `site/`. Mermaid diagrams are supported natively by Zensical.

Documentation sections:

- [Quick start](docs/getting-started/quickstart.md)
- [Provider configuration](docs/getting-started/providers.md)
- [Generate and review stimuli](docs/getting-started/generate-stimuli.md)
- [Salient-feature methodology](docs/concepts/salient-features.md)
- [Architecture overview](docs/architecture/overview.md)
- [Generation pipeline and decision points](docs/architecture/generation-pipeline.md)
- [Dictionary data model](docs/architecture/feature-data-model.md)
- [Security model](docs/architecture/security.md)
- [FAQ](docs/reference/faq.md)
- [Development guide](docs/contributing/development.md)
- [Documentation authoring](docs/contributing/documentation.md)

## Dictionary and provenance

The approved starter dictionary contains shell, train, cat, mug, and elephant. In addition, the JSON now contains an imported candidate bank from the user-supplied `dictionary.md`: 476 source rows consolidated into 417 object candidates with 1,245 candidate feature phrases. Repeated object names and alternate phrasings are consolidated while original feature phrases are retained. These imported candidates are explicitly marked unreviewed. They are searchable in the app, but cannot be used by the generator until an educator reviews the object and its features in the **Review dictionary candidates** workflow. The review interface supports editing descriptions, marking features visual-only, approving or rejecting individual features, and approving or rejecting the object. Approval requires two or three approved visual-only features; rejected and pending features are excluded from generation. The import is based on the supplied export; it is not independently verified as a complete or verbatim extraction of the original interactive dictionary. The original source metadata continues to record that the Wix site's interactive content was not fully accessible during the earlier extraction.

Sources and context:

- [Salient Features Collaborative](https://cvicollaborative.wixsite.com/salientfeatures)
- [PCVIS — Salient Features and Comparative Thought](https://pcvis.vision/educators-and-therapists/salient-features-and-comparative-thought/)

See [data and prompt reference](docs/reference/data-and-prompts.md), [candidate curation guidance](docs/concepts/salient-features.md#imported-dictionary-candidate-bank), and [data model](docs/architecture/feature-data-model.md) for schema, review, and provenance guidance.

## Local database and dictionary management

The application uses a local SQLite database as its runtime dictionary. SQLite is accessed through Python's built-in `sqlite3` module, so no separate database server or installation is required. The database persists outside the PyInstaller executable and is created automatically on first launch.

```mermaid
flowchart TD
    A[PyInstaller application] --> B[Python server and sqlite3]
    B <--> C[(Local SQLite database)]
    C --> D[Objects]
    C --> E[Features and review status]
    C --> F[Aliases and provenance]
    C <--> G[FTS5 full-text search]
    H[Bundled JSON dictionary] -->|First launch seed| C
    I[Import JSON] --> C
    C -->|Export JSON| J[Portable backup]
    K[Search objects and features] --> G
    L[Add new item form] -->|Validated candidate| C
    C --> R[Educator review queue]
    R -->|Edit, approve, or reject features| M[Approved object with 2–3 visual-only features]
    M --> N[Image-generation prompt builder]
```

| Platform | Database location |
|---|---|
| Windows | `%LOCALAPPDATA%\\SalientFeatures\\salient_features.db` |
| Linux | `$XDG_CONFIG_HOME/SalientFeatures/salient_features.db`, or `~/.config/SalientFeatures/salient_features.db` |
| macOS | `~/Library/Application Support/SalientFeatures/salient_features.db` |

FTS5 indexes object names, aliases, categories, and feature descriptions. Use **Add new item to dictionary** to submit a required-field form. Use **Review dictionary candidates** to search the pending queue, edit object and feature descriptions, mark each feature visual-only, and approve or reject each feature. Approving an object requires every feature to have a final decision and two or three approved features marked visual-only. The generator receives only those approved features. Rejected objects remain stored but leave the pending queue. JSON import/export provides a portable backup and distribution format.

See [the database and dictionary architecture](docs/architecture/feature-data-model.md) for schema, storage, and review details.

## Repository map

```text
.
├── data/
│   └── salient_features_dictionary.json
├── docs/
│   ├── architecture/
│   ├── concepts/
│   ├── contributing/
│   ├── getting-started/
│   └── reference/
├── prompts/
│   ├── generate_image.json
│   └── generate_stimuli.json
├── salient_app/
│   ├── static/
│   ├── generation.py
│   └── server.py
├── .env.example
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
├── mkdocs.yml
├── pyproject.toml
└── zensical.toml
```

## Security and privacy

- The server binds to loopback (`127.0.0.1`) only.
- API credentials are read by Python from `.env` and are not returned to the browser.
- Model output is untrusted and is parsed/sanitized before PNG rendering.
- When a hosted provider is selected, prompts and object/feature descriptions are sent to that provider.
- Do not send learner names, student records, photographs of learners, or other sensitive information.
- Do not expose the local server to a network without an authentication and security redesign.

Read [SECURITY.md](SECURITY.md) and the [security architecture page](docs/architecture/security.md).

## Packaging for Windows

The repository includes a PyInstaller spec. On Windows:

```powershell
uv sync
uv run pyinstaller --clean --noconfirm SalientFeatures.spec
```

The executable is created under \`dist/SalientFeaturesStudio.exe\` and uses the project icon in \`assets/\`. Place a separately configured \`.env\` alongside the executable. Do not embed provider secrets in the executable or commit them to source control.

The executable keeps a console window visible for diagnostics. On startup failure, it writes a traceback to \`%LOCALAPPDATA%\\SalientFeatures\\logs\\startup.log\` and waits for Enter so the error is not hidden by a quickly closing window. Run \`SalientFeaturesStudio.exe --smoke-test\` to verify that the bundled interface, dictionary, prompt, and local database initialize correctly without starting the server. The PyInstaller spec collects CairoSVG and cairocffi Python dependencies; Windows builds still need a usable native Cairo runtime for SVG-to-PNG rendering. If GTK3 Runtime is installed in a nonstandard folder, set `CAIROCFFI_DLL_DIRECTORIES` to its `bin` directory before launching the app.

## Known limitations

- The app dictionary includes 417 owner-supplied Markdown source records consolidated into 413 unique object names and approved for application use; the source site's interactive dictionary has not been independently extracted or verified as a complete transcription.
- The current generator produces model-authored SVG vector illustrations, not photorealistic image outputs.
- Each feature variant is generated independently; cross-image consistency is not guaranteed.
- SVG checks are restrictive but do not prove semantic correctness or provide a complete security sandbox.
- Runtime browser testing, screen-reader/magnifier testing, real provider-account testing, and a Windows PyInstaller build must be completed on target systems before release claims are made.
- Generated stimuli require educator review.

## Contributing and support

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Use the [issue tracker](https://github.com/mrhunsaker/Salient-features-for-CVI/issues) for bugs and feature requests. See [SUPPORT.md](SUPPORT.md) for support guidance.

Project governance:
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
