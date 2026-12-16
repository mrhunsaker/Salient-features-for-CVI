# Data, prompts, and output formats

## Dictionary

SQLite is the runtime source of truth for object entries, aliases, features, and review status. The bundled `data/salient_features_dictionary.json` seeds a new local database and remains the portable import/export format. FTS5 searches names, aliases, categories, and feature descriptions. The object selector and search can find approved and candidate records. The educator review queue supports editing object/feature descriptions, marking features visual-only, and approving or rejecting features. Object approval requires two or three approved visual-only features. The generator receives only those explicitly approved features. See [Dictionary and feature data model](../architecture/feature-data-model.md).

## Image prompt

`prompts/generate_image.json` contains:
- System-level generation instructions.
- Canvas and background requirements.
- Salient-feature quality criteria (direct visibility, visual specificity, discriminative value, stability, distinctness, isolatability, and learner-specific relevance).
- Explicit exclusions for function, sound, smell, taste, touch-only texture, inferred purpose, and contextual clues.
- A rule that the model renders the educator-selected feature and must not choose, invent, or substitute features.
- Object illustration constraints.
- Feature-outline requirements.
- Consistency requirements across variants.
- Prohibited output elements and format requirements.

The generator reads the template and appends an object/feature-specific JSON request. Keep prompt rules and code validation aligned: a prompt instruction alone is not an enforcement boundary.

## Stimulus-list prompt

`prompts/generate_stimuli.json` is a separate prompt intended to help propose dictionary entries. Proposed entries must be reviewed and curated before being added to the production dictionary. Prompt-generated content is not automatically trusted or published.

## Output formats

| File | Purpose |
|---|---|
| `*.svg` | Editable vector artwork returned by the model and sanitized locally |
| `*.png` | 2000 × 1400 raster rendering of the sanitized SVG |
| `manifest.json` | Object, provider, feature labels, and corresponding file paths |

The ZIP is generated in memory and returned as a download. It is not written into the repository by the server.

## Attribution and limitations

The source metadata records the Salient Features Collaborative website and related PCVIS article. The imported candidate bank is based on a user-supplied Markdown export; its original row phrases are retained, but the import is not independently verified as a complete or verbatim copy of the original interactive dictionary. Candidate records are unreviewed and are not generation-ready. See the [salient feature concept guide](../concepts/salient-features.md) for interpretation and source context.


## Provider request visibility

Generation runs in a background job so the browser can display progress while the provider request is in flight. The **LLM request activity** panel records, for each feature:

- Request initiation, provider, model, object, and feature.
- Prompt character count and the exact prompt text submitted (expand **View exact prompt sent**).
- Provider response receipt and returned SVG text length.
- Request failures and errors, separately from successful responses.
- Completion of local SVG validation and PNG rendering.

A **Request initiated** event is recorded immediately before the server makes the provider call. A **Provider response received** event is recorded only after a response has been received and parsed. If a connection fails or the provider rejects the request, the log shows a failure instead of implying that generation succeeded. The activity log is local to the running app session and is not a persistent audit database. API credentials are never included in the displayed prompt or activity events.
