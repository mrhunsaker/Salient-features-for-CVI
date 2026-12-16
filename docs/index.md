# Salient Features Studio for CVI

<div class="grid cards" markdown>

-   :material-school: **Educator guide**

    Understand salient visual features, choose learner-relevant targets, and review stimuli.

    [:octicons-arrow-right-24: Teaching framework](concepts/salient-features.md)

-   :material-play-circle: **Get started**

    Install the app, configure a provider, and generate your first feature set.

    [:octicons-arrow-right-24: Quick start](getting-started/quickstart.md)

-   :material-sitemap: **Architecture**

    Follow the browser, local server, provider adapter, SVG validation, and export pipeline.

    [:octicons-arrow-right-24: System architecture](architecture/overview.md)

-   :material-code-braces: **Contribute**

    Set up the development environment, run checks, and propose changes.

    [:octicons-arrow-right-24: Contributor guide](contributing/development.md)

</div>

## What this project does

Salient Features Studio is a local-first application for creating high-contrast visual teaching stimuli. An educator selects an object from a structured dictionary, chooses an AI provider, and requests a family of images. Each variant emphasizes one selected visual feature with a red outline while aiming to keep the object design otherwise consistent.

The application returns a ZIP archive containing editable SVG artwork, rendered PNGs, and a manifest describing the generated variants.

!!! important "Educational review is required"
    Generated artwork and feature descriptions are drafts for educator review—not assessments, diagnoses, or universal prescriptions. The feature set must be checked against the actual image, the learner's visual access, and the instructional purpose before use.

## Start here

1. [Install and launch the application](getting-started/quickstart.md).
2. [Configure an AI provider](getting-started/providers.md).
3. [Generate and inspect a feature set](getting-started/generate-stimuli.md).
4. [Learn the salient-feature selection framework](concepts/salient-features.md).

## Project status and scope

The dictionary currently contains five starter entries: shell, train, cat, mug, and elephant. It is intentionally small. Some records are app-authored illustrative examples; cat and elephant records include source-linked examples from the referenced PCVIS article. The source website's interactive dictionary was not fully extractable, so the included JSON is not represented as a complete transcription.

The current generator asks text-capable models to emit SVG markup. It does not call each provider's proprietary image-generation endpoint. SVG is sanitized and rasterized locally to PNG using CairoSVG.

## Project links

- [Source repository](https://github.com/mrhunsaker/Salient-features-for-CVI)
- [Issue tracker](https://github.com/mrhunsaker/Salient-features-for-CVI/issues)
- [Changelog](https://github.com/mrhunsaker/Salient-features-for-CVI/blob/main/CHANGELOG.md)
- [Security policy](https://github.com/mrhunsaker/Salient-features-for-CVI/blob/main/SECURITY.md)
- [Code of conduct](https://github.com/mrhunsaker/Salient-features-for-CVI/blob/main/CODE_OF_CONDUCT.md)
