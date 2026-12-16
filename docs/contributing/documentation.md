# Documentation authoring

## Toolchain

The documentation uses:
- Zensical to preview and build the static site.
- MkDocs-compatible Markdown structure and configuration concepts.
- Catppuccin Zensical for Latte and Mocha palettes.
- Mermaid fenced code blocks for diagrams.

All documentation dependencies are declared in the default `dev` dependency group in `pyproject.toml`. Run `uv sync` after pulling changes.

## Preview and build

```bash
uv run zensical serve
uv run zensical build
```

## Add a page

1. Create a Markdown file under the appropriate `docs/` subdirectory.
2. Link it from an existing page so readers can discover it.
3. Use descriptive headings and short sections.
4. Add Mermaid diagrams when they clarify a pipeline or decision.
5. Verify relative links.
6. Run a local site build.

## Mermaid

Zensical natively supports Mermaid diagrams in fenced blocks:

```mermaid
flowchart TD
  A[Question] --> B{Decision}
  B -->|Yes| C[Proceed]
  B -->|No| D[Revise]
```

Prefer flowcharts for decisions, sequence diagrams for API interactions, and state diagrams for lifecycle behavior. Keep labels concise and ensure diagrams remain readable on narrow screens.

## Writing standards

- Use "CVI" consistently.
- Distinguish visual properties from functional or sensory descriptions.
- Label app-authored examples and source-linked examples accurately.
- Do not imply that generated output is clinically validated.
- Do not claim tests, accessibility audits, or provider requests were performed unless they were.
- Keep setup commands consistent with `pyproject.toml`.
