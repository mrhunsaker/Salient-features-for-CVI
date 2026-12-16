# Architecture overview

## Design goals

The application is a small local-first web app with a Python backend. The browser handles selection and download interactions; the server loads credentials and communicates with model providers. The model is asked to produce SVG markup, while the application validates and rasterizes the result.

This separation keeps secrets out of browser code and makes all providers share one output pipeline.

## Component map

```mermaid
flowchart LR
    U[Educator] --> B[Browser UI]
    B -->|GET dictionary/config| S[Local Python server]
    B -->|POST object + provider| S
    S -->|202 + job ID| B
    B -->|Poll job status and events| S
    S <--> D[(Local SQLite + FTS5)]
    S --> P[Prompt template]
    S --> A[Provider adapter]
    A -->|HTTPS API| H[Hosted model]
    A -->|HTTP localhost| O[Ollama]
    H --> R[SVG text response]
    O --> R
    R --> V[SVG parser and sanitizer]
    V --> C[CairoSVG]
    C --> N[PNG bytes]
    V --> Z[ZIP writer]
    N --> Z
    Z -->|Job archive| S
    S -->|Download ZIP when complete| B
    B --> DL[Downloaded archive]
```

## Local SQLite database and dictionary workflow

The application uses a persistent, per-user SQLite database as its runtime source of truth. Python's built-in `sqlite3` module is used; no separate database server or installer is required. The bundled JSON dictionary seeds a new local database and remains the portable import/export format.

```mermaid
flowchart TD
    A[PyInstaller application] --> B[Python server and sqlite3]
    B <--> C[(Local SQLite database)]
    C --> D[Objects]
    C --> E[Features and review status]
    C --> F[Aliases and provenance]
    C <--> G[FTS5 full-text index]
    H[Bundled JSON dictionary] -->|First launch seed| C
    I[Import JSON] --> C
    C -->|Export JSON| J[Portable dictionary backup]
    K[Dictionary search] --> G
    L[Add new item form] -->|Validated candidate| C
    C --> R[Educator review queue]
    R -->|Edit and approve 2–3 visual-only features| M[Approved object]
    M --> N[Image-generation prompt builder]
```

### Database locations

| Platform | Persistent location |
|---|---|
| Windows | `%LOCALAPPDATA%\\SalientFeatures\\salient_features.db` |
| Linux | `$XDG_CONFIG_HOME/SalientFeatures/salient_features.db`, or `~/.config/SalientFeatures/salient_features.db` when XDG_CONFIG_HOME is unset |
| macOS | `~/Library/Application Support/SalientFeatures/salient_features.db` |

The database is stored outside the executable bundle and PyInstaller extraction directory. Application upgrades therefore do not replace user-created entries or educator review decisions. The application creates the directory and database on first launch.

### Search, add, import, and export

SQLite FTS5 indexes object names, aliases, categories, and feature descriptions. The dictionary search endpoint queries this index and returns both approved entries and review-only candidates. The **Add new item to dictionary** form requires an object name, category, description, source/provenance, and at least one candidate feature description. New submissions are saved as unapproved candidates. The **Review dictionary candidates** interface provides a searchable queue to edit object details and feature names/descriptions, mark features visual-only, and assign pending, approved, or rejected decisions. Object approval requires a final decision for every existing feature, two or three approved features, and visual-only set to true for each approved feature. Rejected features remain in the record but are excluded from generation. Rejected objects remain stored but leave the pending queue. The generation data layer independently returns only approved objects with two or three approved visual-only features.

The **Export dictionary JSON** action exports approved entries and candidates. **Import dictionary JSON** adds records whose identifiers are not already present and preserves existing local records rather than overwriting educator edits. Keep exported JSON backups in a separate safe location.

\n## Repository layout

| Path | Responsibility |
|---|---|
| `salient_app/server.py` | Local HTTP server, API routes, .env loading, browser-origin check |
| `salient_app/database.py` | SQLite schema, FTS5 index, dictionary import/export, and educator review rules |
| `salient_app/generation.py` | Provider adapters, prompt assembly, SVG sanitization, PNG rendering, ZIP assembly |
| `salient_app/static/` | Browser UI, styles, and client-side JavaScript |
| `data/salient_features_dictionary.json` | Object entries, features, methodology, provenance, review requirements |
| `prompts/generate_image.json` | SVG stimulus generation instructions and constraints |
| `prompts/generate_stimuli.json` | Prompt for proposing future dictionary entries |
| `.env.example` | Documented configuration template; contains no credentials |
| `zensical.toml` | Zensical site configuration |
| `docs/` | User, educator, architecture, and contributor documentation |

## Runtime boundaries

- The server binds to loopback (`127.0.0.1`), not all network interfaces.
- The browser receives provider status and model names, not API key values.
- Provider requests originate from Python.
- Generated SVG is treated as untrusted model output.
- The SVG is parsed, constrained, and converted locally.
- The archive is returned as a ZIP download.

## API surface

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/config` | Returns provider configured status, model names, and default provider |
| GET | `/api/dictionary` | Returns approved entries and all local dictionary items |
| GET | `/api/dictionary/search?q=` | FTS5 search across names, aliases, categories, and features |
| GET | `/api/dictionary/review` | Returns candidates awaiting educator review |
| GET | `/api/dictionary/export` | Exports the local dictionary as JSON |
| POST | `/api/dictionary/items` | Adds a validated review-only candidate |
| POST | `/api/dictionary/review` | Saves edits or approves/rejects a candidate |
| POST | `/api/dictionary/import` | Imports JSON without overwriting existing records |
| POST | `/api/generate` | Starts a background generation job; returns a job ID (HTTP 202) |
| GET | `/api/generate/status?job_id=` | Returns job state and request/response activity events, including the exact prompt submitted |
| GET | `/api/generate/download?job_id=` | Returns the ZIP after the job completes |

The generation-start request is intentionally small. It accepts identifiers, not arbitrary prompts, filesystem paths, output paths, or provider URLs. The server records a `request_started` event immediately before each provider call, including the exact prompt text, provider, model, and feature. It records `response_received` only after a provider response is parsed, or `request_failed` if the call fails. The browser polls job status and displays these events while generation runs. Job state and prompt activity are held in memory for the lifetime of the app process; they are not a persistent audit log.

## Design decisions

### Why a local server?

The browser must not hold provider API keys. A local Python process can read `.env`, call the provider, validate results, and return only generated files.

### Why SVG as the common model output?

Text-capable models can produce structured vector markup. SVG also provides an editable artifact and can be rendered locally to PNG. This avoids pretending that every provider exposes the same native image-generation API.

### Why independent feature requests?

The current implementation makes one request per feature. This is straightforward and keeps each prompt focused, but consistency across variants is not guaranteed. A future design could generate one base SVG and derive feature variants from a shared geometry source.

### Why local rasterization?

CairoSVG provides a provider-independent conversion step. The model does not need to produce binary PNG data.
