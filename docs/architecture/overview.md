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
    S --> D[(Dictionary JSON)]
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
    Z -->|ZIP response| B
    B --> DL[Downloaded archive]
```

## Repository layout

| Path | Responsibility |
|---|---|
| `salient_app/server.py` | Local HTTP server, API routes, .env loading, browser-origin check |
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
| GET | `/api/dictionary` | Returns dictionary entries for the object selector |
| POST | `/api/generate` | Accepts object and provider identifiers; returns a ZIP |

The generation request is intentionally small. It accepts identifiers, not arbitrary prompts, filesystem paths, output paths, or provider URLs.

## Design decisions

### Why a local server?

The browser must not hold provider API keys. A local Python process can read `.env`, call the provider, validate results, and return only generated files.

### Why SVG as the common model output?

Text-capable models can produce structured vector markup. SVG also provides an editable artifact and can be rendered locally to PNG. This avoids pretending that every provider exposes the same native image-generation API.

### Why independent feature requests?

The current implementation makes one request per feature. This is straightforward and keeps each prompt focused, but consistency across variants is not guaranteed. A future design could generate one base SVG and derive feature variants from a shared geometry source.

### Why local rasterization?

CairoSVG provides a provider-independent conversion step. The model does not need to produce binary PNG data.
