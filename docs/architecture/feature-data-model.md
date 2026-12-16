# Dictionary and feature data model

## Source file

The dictionary is stored in `data/salient_features_dictionary.json`. It is loaded by the Python generator and exposed to the browser through `GET /api/dictionary`.

The file contains:
- Schema version and title.
- Source provenance and extraction limitations.
- A methodology definition and include/exclude guidance.
- Recommended feature count and learner-specificity principle.
- Object entries and their feature records.
- Review requirements.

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

| Field | Meaning |
|---|---|
| `id` | Stable machine identifier used by UI and output paths |
| `label` | Human-readable object or feature name |
| `status` | Provenance classification for the entry |
| `visual_features` | Candidate feature records for that object |
| `description` | Expanded visual description used in prompt assembly |
| `visual_only` | Eligibility flag checked by the generator |
| `source_note` | Optional explanatory provenance note |

Feature IDs should be stable, lowercase, and hyphen-separated. Changing an ID changes archive filenames and may affect downstream references.

## Entry eligibility

The current generator requires between two and three feature records, and every record must explicitly set `visual_only` to boolean `true`. It does not currently enforce all educational quality criteria programmatically. Human review remains necessary.

## Provenance status

Current records use:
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
