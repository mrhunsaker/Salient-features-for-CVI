# Data, prompts, and output formats

## Dictionary

SQLite is the runtime source of truth for object entries, aliases, features, and review status. The bundled `data/salient_features_dictionary.json` seeds a new local database and remains the portable import/export format. FTS5 searches names, aliases, categories, and feature descriptions. The object selector and search can find approved and candidate records. The educator review queue supports editing object/feature descriptions, marking features visual-only, and approving or rejecting features. Object approval requires two or three approved visual-only features. The generator receives only those explicitly approved features. See [Dictionary and feature data model](../architecture/feature-data-model.md).

## Image prompt

`prompts/generate_image.json` contains:
- System-level generation instructions.
- Canvas and background requirements.
- Salient-feature quality criteria (direct visibility, visual specificity, discriminative value, stability, distinctness, isolatability, and learner-specific relevance).
- Explicit exclusions for function, sound, smell, taste, touch-only texture, inferred purpose, and contextual clues.
- Instructions to draw one complete, recognizable object before tracing any features.
- Required `object-art` and `feature-overlays` SVG groups.
- One independently toggleable, hidden-by-default trace group per approved feature, keyed by its exact feature ID.
- Canvas, background, visual-feature, and SVG safety constraints.

The generator assembles one object-level request containing the object name, visual brief, and every approved feature description. The model returns one complete object drawing with feature traces placed over that same drawing. It must not return a feature-only image or create replacement object variants. The generator validates the required SVG structure before the preview or ZIP is made.

## Stimulus-list prompt

`prompts/generate_stimuli.json` is a separate prompt intended to help propose dictionary entries. Proposed entries must be reviewed and curated before being added to the production dictionary. Prompt-generated content is not automatically trusted or published.

## Output formats

| File | Purpose |
|---|---|
| `object.svg` / `object.png` | Complete object with no feature outlines |
| Feature `*.svg` / `*.png` | Same object with exactly one selected feature trace visible |
| `manifest.json` | Object, provider, base-image paths, and feature variant paths |

The complete object SVG is returned to the browser as soon as the SVG passes validation, while local feature-variant rendering and ZIP packaging continue. Feature groups start hidden and are toggled in place when the educator selects or clears feature controls. The ZIP is optional and can be downloaded after inspecting the preview. It includes the clean object image and one outlined variant per feature.

## Attribution and limitations

The dictionary contains 418 unique object entries, representing 417 imported records from the repository owner's supplied `dictionary.md` export plus five application/reference examples. Four source records whose object names overlapped existing reference examples are merged into those entries. The imported source records are approved for inclusion in the app at the repository owner's direction. Their original feature wording is retained in `source_text` and `source_variants`; each record now has an application category, an object description, and a provenance note. All 1,259 current feature records are explicitly marked visual-only and approved for generation. This approval is an editorial decision for application use, not independent verification against the source website or a claim that each feature is universally salient for every learner. Educators should individualize the feature set and confirm visibility in the selected image. The source website's interactive dictionary was not independently extracted; the Markdown export is the provenance for these imported records. See the [salient feature concept guide](../concepts/salient-features.md) for interpretation and source context.


## Provider request visibility

Generation runs in a background job so the browser can display progress while the provider request is in flight. The **LLM request activity** panel records, for each feature:

- Request initiation, provider, model, object, and feature.
- Prompt character count and the exact prompt text submitted (expand **View exact prompt sent**).
- Provider response receipt and returned SVG text length.
- Request failures and errors, separately from successful responses.
- Completion of local SVG validation and PNG rendering.

A **Request initiated** event is recorded immediately before the server makes the provider call. A **Provider response received** event is recorded only after a response has been received and parsed. If a connection fails or the provider rejects the request, the log shows a failure instead of implying that generation succeeded. The activity log is local to the running app session and is not a persistent audit database. API credentials are never included in the displayed prompt or activity events.


## Dictionary approval and visual-only policy

The bundled JSON now contains 418 unique approved object entries: 417 imported source records consolidated into 413 unique object names, plus five app/reference examples. Four imported records whose object names overlapped reference examples are merged into those entries. Imported records are categorized and include a concise object description and a provenance note. The source phrases remain available in `source_text` and `source_variants`.

Every current feature record (1,259 total after consolidating one duplicate feature label) is marked `visual_only: true` and `review_status: approved`. Feature descriptions refer to visible image content, not object use, sound, touch, smell, or taste. A small number of source phrases were clarified where the original wording included a nonvisual or ambiguous term. The original source wording remains preserved in `source_text`.

On first launch after this seed update, an existing local SQLite database promotes matching imported candidate records in place, marks their features approved for generation, and refreshes the full-text search index. Existing unrelated educator-created records are not automatically promoted.
