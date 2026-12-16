# Salient visual features

## Working definition

A salient feature is a **visible, distinguishing element** that helps a learner notice, compare, discriminate, or recognize a target. In this project, the term is used narrowly for visual information that can be represented in an image and explicitly highlighted.

Examples include an object's contour, a distinctive part, the arrangement of parts, or a stable visual pattern. A feature is not automatically salient simply because it is noticeable to an adult. It should be relevant to the target, visible in the selected representation, and useful for the learner's current instructional purpose.

## The selection principle

Choose the smallest useful set of clearly visible, discriminative details for the particular learner and the particular image. The current generation workflow accepts two or three educator-reviewed visual-only features for an approved object entry. This is an application constraint for a manageable stimulus set, not a claim that every object has exactly two or three salient features. The imported candidate dictionary may contain more suggestions; those suggestions must be reviewed and curated before they are moved into the approved `entries` collection.

There is no universally correct feature set for an object. A feature set is a working instructional hypothesis to be reviewed and individualized—not a diagnostic rule or a fixed property of the object.

## Include and exclude

| Consider including | Exclude as a visual feature |
|---|---|
| Overall shape or contour | What the object is used for |
| Visible parts | Sound it makes |
| Spatial arrangement of parts | Texture known only through touch |
| Distinctive visible pattern | Smell or taste |
| Stable, discriminative color in the selected context | Inferred purpose or category stereotype |
| Relative size/shape relationships that are actually depicted | Contextual clues that identify the object without describing it |

Color should be used cautiously. It is useful only when it is stable in the relevant context and genuinely helps distinguish the target. A color that varies widely across real examples may be a poor defining feature.

## Feature-selection decision process

```mermaid
flowchart TD
    A[Choose target object and instructional goal] --> B[Inspect the actual image]
    B --> C{Can the candidate be seen directly?}
    C -->|No| X[Reject: not visually represented]
    C -->|Yes| D{Is it a visual property or visible part?}
    D -->|No| X
    D -->|Yes| E{Does it help distinguish or recognize this target?}
    E -->|No| Y[Reject or replace with a stronger candidate]
    E -->|Yes| F{Is it useful for this learner and goal?}
    F -->|No| Y
    F -->|Yes| G{Can it be isolated and outlined clearly?}
    G -->|No| H[Revise image or feature wording]
    G -->|Yes| I[Retain as a candidate feature]
    I --> J{Are two or three clear candidates available?}
    J -->|No| K[Use fewer; do not invent features]
    J -->|Yes| L[Educator review and approve]
    K --> L
```

## Operational questions

For each proposed feature, ask:

1. **Visibility:** Can the learner see the feature in this exact image? Is it large enough and sufficiently contrasted?
2. **Specificity:** Does the description identify a particular visual property rather than a broad category or function?
3. **Discriminative value:** Does the feature help distinguish this target from plausible alternatives?
4. **Stability:** Is the feature reasonably consistent across relevant examples, or is it incidental to one illustration?
5. **Isolability:** Can an outline identify it without obscuring the feature or accidentally including unrelated parts?
6. **Learner relevance:** Does this feature fit the learner's visual access, preferences, experience, and current goal?

## Examples from the starter dictionary

| Object | Candidate visual feature | Why it is visual |
|---|---|---|
| Shell | Curved outer shell edge | Describes the visible contour |
| Shell | Radial ridges | Describes visible lines on the shell |
| Train | Row of rectangular windows | Describes repeated visible parts and arrangement |
| Cat | Two pointed triangular ears | Describes visible shape and position |
| Cat | Long lines extending from muzzle | Describes visible whiskers |
| Mug | Large curved side handle | Describes a visible attached part |
| Elephant | Long trunk | Describes a visible body part |

These are starter examples, not universal recommendations. Some entries are app-authored illustrations; cat and elephant examples are source-linked to the PCVIS article listed below. The full interactive source dictionary was not available for complete extraction.


## Imported dictionary candidate bank

A user-supplied Markdown export has been imported into the JSON as a separate `candidate_entries` collection. The import consolidates repeated object names while retaining alternate spellings and the original feature phrases in `source_variants`. Candidate feature phrases are intentionally marked `unreviewed`; they are not the same as approved `visual_features` and are not exposed to the image-generation workflow.

Use these records as a starting point for educator curation, not as an authoritative or universal feature list. The source includes inconsistent specificity, duplicated ideas, possible typos, variable feature counts, and occasional nonvisual or context-dependent descriptions. Each candidate must be checked against the actual target image and the learner's instructional goal.

### Curation decision checklist

For every proposed feature:

1. **Direct visibility:** Is it actually shown in this exact image, at a size and contrast the learner can access?
2. **Visual description:** Does it describe a shape, contour, visible part, spatial relationship, pattern, or defensible stable color—not function, touch, sound, smell, taste, or inferred purpose?
3. **Discriminative value:** Does it help distinguish or recognize the target rather than describe an incidental detail?
4. **Stability:** Is it characteristic enough for the intended examples, or is it variable (such as color, accessories, pose, or clothing)?
5. **Distinctness:** Is it meaningfully different from the other selected features?
6. **Isolability:** Can it be highlighted clearly without covering it or including unrelated parts?
7. **Learner relevance:** Is it useful for this learner and this instructional objective?

Reject or rewrite a candidate when any answer is no or uncertain. Do not force the current two-to-three-feature generation limit; use only the number of features that are genuinely clear and useful. If fewer than two qualify, keep the object in the candidate bank until the workflow supports fewer-feature sets or the entry can be appropriately revised.
\n## Instructional use

A feature image can support activities such as:

- Noticing a single feature in a complex object.
- Comparing two depictions that differ in one highlighted visual detail.
- Matching an isolated feature to the whole object.
- Comparing examples and non-examples.
- Moving from a highlighted feature toward an unmarked whole-object image.

The appropriate activity, visual complexity, contrast, image size, presentation distance, and pacing must be individualized. This application does not prescribe a CVI intervention protocol.

## Source context and attribution

The starter dictionary records source provenance in `data/salient_features_dictionary.json`. Relevant context:

- [Salient Features Collaborative](https://cvicollaborative.wixsite.com/salientfeatures) — source site and About page. Its interactive dictionary entries were not available through the extraction performed for this project.
- [PCVIS: Salient Features and Comparative Thought](https://pcvis.vision/educators-and-therapists/salient-features-and-comparative-thought/) — related article containing cat, elephant, and train examples.

The app's starter examples must not be described as a complete transcription of the Collaborative's dictionary. See [data provenance](../reference/data-and-prompts.md).

## Safeguards

- Do not force three features when only two are clear and useful.
- Do not present one feature set as correct for every learner.
- Do not infer an unshown feature from an object's typical form.
- Do not use generated images as a substitute for educator judgment.
- Re-check the feature after any change to the image, crop, viewpoint, or illustration style.
