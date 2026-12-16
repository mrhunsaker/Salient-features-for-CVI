# Data, prompts, and output formats

## Dictionary

`data/salient_features_dictionary.json` is the source of truth for object entries and feature metadata. See [Dictionary and feature data model](../architecture/feature-data-model.md).

## Image prompt

`prompts/generate_image.json` contains:
- System-level generation instructions.
- Canvas and background requirements.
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

The source metadata records the Salient Features Collaborative website and related PCVIS article. The current entries are not a complete copy of the interactive dictionary. See the [salient feature concept guide](../concepts/salient-features.md) for interpretation and source context.
