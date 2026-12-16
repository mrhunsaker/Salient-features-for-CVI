# Changelog

All notable project changes are documented here. This project currently uses a lightweight Keep a Changelog structure; versioning follows Semantic Versioning where practical.

## [Unreleased]

### Added
- Added an educator review queue for dictionary candidates, with editable object and feature descriptions, visual-only flags, per-feature approve/reject decisions, and object-level approval/rejection.
- Enforced the generation gate in the SQLite query: only educator-approved objects with two or three explicitly approved visual-only features reach the generator.
- Added tests for review-queue behavior, rejection, and approval validation.
- Imported the user-supplied CVI salient-features Markdown table as a separate review-only candidate bank: 476 source rows consolidated into 417 object candidates and 1,245 candidate feature phrases, retaining source variants.
- Added explicit salient-feature quality criteria and visual-rendering safeguards to the image-generation prompt and provider prompt assembly.
- Expanded educator curation and data-model documentation for imported candidate records.
- Zensical documentation site with Catppuccin Latte and Mocha palettes.
- MkDocs-compatible documentation configuration and Mermaid diagrams.
- Comprehensive quick-start, provider, educator methodology, architecture, data-model, security, and contributor documentation.
- Contributor governance files, security policy, support guidance, citation metadata, and GitHub issue/PR templates.
- Documentation build workflow.
- Documentation tooling in the default development dependency group so `uv sync` installs it.

### Changed
- Expanded README with setup instructions, provider configuration, pipeline explanation, feature-selection principles, limitations, and Shields.io badges.

## [0.2.0] - 2026-12-16

### Added
- Multi-provider SVG stimulus generation for OpenAI, OpenRouter, Anthropic Claude, Google Gemini, and Ollama.
- Server-side provider credential loading from `.env`.
- SVG validation/sanitization, local CairoSVG PNG rendering, and ZIP export with manifest.
- Provider configuration UI and generation endpoint.
- Starter dictionary entries and image-generation prompt.

### Notes
- The generation workflow asks text-capable models to produce SVG markup; it does not use each provider's proprietary image-generation endpoint.
- Dictionary extraction from the interactive source site is partial; starter entries include app-authored and source-linked examples.
- Runtime provider, accessibility, and Windows packaging validation remain necessary.

[Unreleased]: https://github.com/mrhunsaker/Salient-features-for-CVI/compare/main...docs/comprehensive-zensical-site
