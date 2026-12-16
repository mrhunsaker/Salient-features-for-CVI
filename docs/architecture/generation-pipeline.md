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
    participant PNG as CairoSVG
    participant ZIP as ZIP writer

    E->>UI: Select object and provider
    UI->>API: GET /api/config and /api/dictionary
    API-->>UI: Provider status and dictionary
    E->>UI: Generate
    UI->>API: POST /api/generate
    API->>G: object_id, provider
    G->>G: Validate object and 2–3 visual-only features
    loop Each selected feature
        G->>G: Assemble feature-specific prompt
        G->>M: Request SVG text
        M-->>G: SVG response
        G->>SVG: Parse and sanitize
        SVG-->>G: Valid constrained SVG
        G->>PNG: Render 2000 × 1400 PNG
        PNG-->>G: PNG bytes
        G->>ZIP: Add SVG and PNG
    end
    G->>ZIP: Add manifest.json
    ZIP-->>API: ZIP bytes
    API-->>UI: application/zip response
    UI-->>E: Download archive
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

### 4. Did the model return usable SVG?

The response extractor reads the text field for the selected provider. The SVG cleaner then:

- Removes common Markdown code fences and extracts the SVG document.
- Parses the response as XML.
- Requires an SVG root element.
- Sets the canvas to 1000 × 700 with a matching viewBox.
- Removes active or unsupported elements such as scripts, embedded foreign content, media, filters, and animation.
- Removes event-handler attributes and external references.
- Rejects text elements.
- Inserts a solid black background.
- Requires the specified red highlight color.

If the result fails validation, generation stops with an error rather than silently exporting an invalid stimulus.

### 5. Can the SVG be rasterized?

CairoSVG renders the sanitized SVG to a 2000 × 1400 PNG. A conversion failure aborts the run.

### 6. Can the archive be completed?

The archive contains a clean base object SVG/PNG and one SVG/PNG variant per feature. The preview endpoint returns the base SVG as soon as the job completes; ZIP download is a separate educator action.

## Prompt assembly

The image prompt template supplies global drawing constraints. The generator adds a JSON stimulus request containing:

- Object name.
- Object visual brief, if present.
- Target feature ID and label.
- Feature description.
- All features for context.
- A request to use the same base design while highlighting only the requested feature.

One prompt is assembled per feature. The generation rules in `prompts/generate_image.json` remain the source of truth for image constraints.

## Current limitations

- The model must still correctly align each trace with the whole-object drawing; structural validation cannot prove semantic accuracy.
- The app validates basic SVG structure and selected constraints; it does not semantically prove that the correct physical feature was outlined.
- SVG sanitization is a defense-in-depth measure, not a guarantee that every malicious or malformed document is harmless.
- A provider may truncate output or return prose instead of SVG.
- The current HTTP handler performs generation synchronously for the request, so long CPU inference can keep that request open.

## Potential future pipeline

A more consistent future architecture could generate a base SVG once, define named feature regions in that SVG, and derive each variant by adding an outline to one region. This would reduce independent-generation drift, but requires the model to provide reliable semantic region identifiers and would need its own validation and review workflow.
