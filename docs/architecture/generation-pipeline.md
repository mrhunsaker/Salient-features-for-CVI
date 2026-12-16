# Generation pipeline and decision points

## End-to-end sequence

```mermaid
sequenceDiagram
    autonumber
    participant E as Educator
    participant UI as Browser UI
    participant API as Local server
    participant G as Generator
    participant M as Model provider
    participant SVG as SVG validator
    participant ZIP as ZIP writer

    E->>UI: Select approved object and provider
    E->>UI: Generate object and feature traces
    UI->>API: POST /api/generate
    API->>G: object_id, provider
    G->>G: Validate object and 2–3 visual-only features
    G->>G: Assemble one whole-object prompt with all feature IDs
    G->>M: Request one complete object + feature-map SVG
    M-->>G: SVG with object-art and hidden feature groups
    G->>SVG: Validate whole object and each feature trace group
    SVG-->>G: Sanitized SVG; all feature groups hidden
    G-->>API: Preview-ready event with clean base SVG
    API-->>UI: Preview-ready event
    UI->>API: GET /api/generate/preview
    API-->>UI: Complete base SVG and manifest
    UI-->>E: Show unoutlined whole object immediately
    G->>ZIP: Create clean base and one variant per feature
    ZIP-->>API: Archive and manifest
    API-->>UI: Job complete
    E->>UI: Toggle salient-feature controls
    UI->>UI: Show/hide traces over the same object art
    E->>UI: Download ZIP when ready
    UI->>API: GET /api/generate/download
    API-->>UI: application/zip
```

## Decision points

### 1. Is the provider configured?

The UI uses `GET /api/config` to show which providers are available. Hosted providers are considered configured when the relevant key is present. Ollama is considered configured when its local tags endpoint responds.

A configured status means the credential or endpoint is present/reachable; it does not guarantee that the account can use the selected model.

### 2. Is the dictionary entry eligible?

The generator resolves the requested object ID against the dictionary. It rejects unknown objects and entries that do not contain two or three features explicitly marked `visual_only: true`.

This prevents a browser request from injecting arbitrary object prompts and keeps generation tied to reviewed dictionary data.

### 3. Which provider adapter is used?

The provider identifier selects one fixed adapter and endpoint. Model names and endpoints are configured on the server. The browser cannot submit an arbitrary provider URL.

### 4. Does the model return a complete object and all feature traces?

The response must be one complete SVG with:
- A non-empty `<g id="object-art">` containing the entire recognizable object, with no red feature highlights.
- A `<g id="feature-overlays">` containing one child group per approved feature.
- An exact `data-feature-id` on each child group.
- A red trace in each feature group.
- All feature groups hidden by default.

The SVG cleaner also removes common Markdown fences, parses XML, sets the 1000 × 700 viewBox, removes active or unsupported elements, removes event-handler attributes and external references, rejects text elements, and inserts a solid black background.

If the whole object or any feature group is missing, generation fails. It does not accept a feature-only image or silently substitute another feature.

### 5. How is the preview assembled?

As soon as the complete SVG passes validation, the background job stores the base SVG and exposes `GET /api/generate/preview?job_id=...`, while local PNG and ZIP packaging continues. The browser loads the SVG's object-art group into the preview canvas and loads the feature groups as separate overlays. Every feature starts hidden, so the educator first sees the complete original object. Selecting a feature reveals only its matching trace group; clearing all feature selections restores the unoutlined object without another model request.

### 6. How is the ZIP prepared?

The archive contains the clean base object SVG/PNG and one SVG/PNG variant per feature, plus a manifest. The base image and variants all use the same object geometry. ZIP download is separate from generation and preview, so the educator can inspect the object and toggle feature traces before downloading.

## Prompt assembly

The generator makes one prompt per object, not one prompt per feature. The JSON request contains the object name and visual brief plus every approved feature ID, label, and description. The prompt requires the model to draw the complete object once in `object-art`, then trace each feature in a separate hidden group within `feature-overlays`. Feature groups are positioned over the same object coordinate system; they do not contain replacement object drawings.

`prompts/generate_image.json` is the source of truth for these constraints.

## Current limitations

- Structural validation cannot prove that a trace semantically identifies the correct physical feature. Educators must inspect the preview and individual overlays.
- The model must correctly align every feature trace with the whole-object drawing; the app cannot independently infer whether the trace is accurate.
- SVG sanitization is a defense-in-depth measure, not a guarantee that every malformed document is harmless.
- A provider may truncate output or return prose instead of SVG.
- The whole-object preview is available as soon as the SVG passes validation; ZIP download remains unavailable until all PNG variants are packaged.

