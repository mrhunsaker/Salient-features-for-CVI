# Dictionary and feature data model

## Source file

The dictionary is stored in `data/salient_features_dictionary.json`. It is loaded by the Python generator and exposed to the browser through `GET /api/dictionary`.

The file contains:
- Schema version and title.
- Source provenance and extraction limitations.
- A methodology definition and include/exclude guidance.
- Recommended feature count and learner-specificity principle.
- Approved object entries and their feature records.
- A separate imported `candidate_entries` bank containing unreviewed source suggestions and original source variants.
- `source_datasets` provenance for imported source files.
- Review requirements.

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
    R -->|Edit, approve, or reject features| M[Approved object with 2–3 visual-only features]
    M --> N[Image-generation prompt builder]
```

### Database locations

| Platform | Persistent location                                                                                                                          |
|:---------|:--------------------------------------------------------------------------------------------------------------------------------------------:|
| Windows  | `%LOCALAPPDATA%\SalientFeatures\salient_features.db`                                                                                         |
| Linux    | `$XDG_CONFIG_HOME/SalientFeatures/salient_features.db`, or `~/.config/SalientFeatures/salient_features.db` when XDG_CONFIG_HOME is unset     |
| macOS    | `~/Library/Application Support/SalientFeatures/salient_features.db`                                                                          |

The database is stored outside the executable bundle and PyInstaller extraction directory. Application upgrades therefore do not replace user-created entries or educator review decisions. The application creates the directory and database on first launch.

### Search, add, import, and export

SQLite FTS5 indexes object names, aliases, categories, and feature descriptions. The dictionary search endpoint queries this index and returns approved entries and review-only candidates. The **Add new item to dictionary** form requires an object name, category, description, source/provenance, and at least one candidate feature description. New submissions are saved as unapproved candidates. The **Review dictionary candidates** interface provides a searchable queue where educators can edit the object name, category, description, and provenance; edit each feature name and observable description; mark a feature visual-only; and assign a pending, approved, or rejected decision.

An object can be approved for generation only when every feature has a final decision, two or three features are approved, and every approved feature is explicitly marked visual-only. Pending and rejected features are retained in the database but are not passed to the generator. Rejecting an object marks it rejected and removes it from the pending queue without deleting its provenance. The generator independently filters for approved objects and approved visual-only features, so UI state alone cannot grant generation access.

The **Export dictionary JSON** action exports approved entries and candidates. **Import dictionary JSON** adds records whose identifiers are not already present and preserves existing local records rather than overwriting educator edits. Keep exported JSON backups in a separate safe location.

## Object entry

A simplified entry:

```json
{
  "id": "cat",
  "label": "Cat",
  "status": "source_linked_reference_example",
  "visual_features": [
    {
      "id": "cat-ears",
      "label": "Two pointed triangular ears",
      "description": "Two pointed shapes at the top of the head.",
      "visual_only": true
    }
  ]
}
```

## Field semantics

| Field             | Meaning                                                          |
|-------------------|:----------------------------------------------------------------:|
| `id`              | Stable machine identifier used by UI and output paths            | 
| `label`           | Human-readable object or feature name                            |
| `status`          | Provenance classification for the entry                          | 
| `visual_features` | Educator-reviewed visual feature records eligible for generation |
| `description`     | Expanded visual description used in prompt assembly              |
| `visual_only`     | Eligibility flag checked by the generator                        |
| `source_note`     | Optional explanatory provenance note                             |

Feature IDs should be stable, lowercase, and hyphen-separated. Changing an ID changes archive filenames and may affect downstream references.

## Imported candidate entries

`candidate_entries` stores the user-supplied dictionary export without treating every row as approved instructional content. Repeated object names are consolidated; alternate spellings are kept in `aliases`; original feature phrases are kept in `source_variants`; and split phrases are stored as `candidate_features` with `review_status: unreviewed` and `visual_only: null`. These are editorial candidates only. Candidate records are searchable and visible in the review queue, but they cannot be generated directly. Only an object explicitly approved through the educator review workflow, with two or three approved visual-only features, is returned to the generation pipeline.

To promote a candidate, an educator must inspect the actual image, revise each selected phrase into a specific observable visual description, confirm discriminative and learner-specific value, set `visual_only: true`, and approve two or three features in the review interface. Features rejected or left pending are not passed to generation. Do not simply approve imported phrases without inspection.

The current import contains **476 source rows**, consolidated into **417 object candidates** and **1,245 candidate feature phrases**. These counts describe the supplied file's records after the import's simple normalization; they do not establish that the source export is complete or authoritative.

## Entry eligibility

The generator requires an approved object with two or three feature records. The database query and generation validation both require `approved_for_generation` and `visual_only: true`. The educator workflow enforces the review state, but it cannot determine whether a description is pedagogically appropriate; human review against the actual image and learner's instructional goal remains necessary.

## Provenance status

Current approved records use:
- `illustrative_app_example` for app-authored starter examples.
- `source_linked_reference_example` for examples associated with the cited PCVIS article.

Do not relabel an app-authored example as a source transcription. The interactive Wix dictionary was not fully available for extraction. Update the source metadata whenever additional authoritative source material is obtained.

## Adding or editing an entry

1. Identify a target object and the instructional use.
2. Inspect the actual image representation.
3. Propose only visible, discriminative features.
4. Exclude nonvisual properties and contextual clues.
5. Check that each feature can be isolated and outlined.
6. Record provenance and uncertainty accurately.
7. Validate the JSON.
8. Have a CVI-informed educator review the entry.
9. Generate sample stimuli and inspect the results.

Example JSON validation:

```bash
python -m json.tool data/salient_features_dictionary.json > /dev/null
```

## Data governance

The dictionary is a teaching aid, not a clinical taxonomy. A learner's feature set may differ from another learner's. Keep descriptions concrete, observable, and tied to the selected depiction. Do not encode sensitive learner information in dictionary records or generated archive metadata.
