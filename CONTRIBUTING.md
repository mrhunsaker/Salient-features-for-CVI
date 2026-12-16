# Contributing

Thank you for considering a contribution. This project combines software engineering with educational content about salient visual features for learners with CVI. Changes should be technically sound, accessible, and careful about educational claims.

## Before opening an issue

- Search existing issues and pull requests.
- Use the bug report or feature request template.
- Do not include API keys, personal learner information, student records, or identifiable learner images.
- For security vulnerabilities, follow [SECURITY.md](SECURITY.md) instead of filing a public issue.

## Development setup

Requirements: Python 3.10+, uv, and Git.

```bash
git clone https://github.com/mrhunsaker/Salient-features-for-CVI.git
cd Salient-features-for-CVI
uv sync
```

Run the application:

```bash
uv run serve --open
```

Preview documentation:

```bash
uv run zensical serve
```

Build documentation:

```bash
uv run zensical build
```

## Contribution workflow

1. Open or identify an issue describing the problem or proposed change.
2. Create a focused branch from the appropriate base.
3. Make the smallest coherent change.
4. Add or update tests and documentation where appropriate.
5. Run the relevant validation commands.
6. Review the diff for secrets, generated files, unrelated formatting, and unsupported claims.
7. Open a pull request using the template and describe validation honestly.

## Validation

At minimum, run the relevant checks:

```bash
python -m json.tool data/salient_features_dictionary.json > /dev/null
python -m json.tool prompts/generate_image.json > /dev/null
python -m json.tool prompts/generate_stimuli.json > /dev/null
uv run zensical build
```

If you add automated tests, run them and report the command and result. Provider integration tests require a real provider endpoint and valid credentials; never claim they passed if they were not run.

## Educational-content requirements

Changes to feature descriptions or dictionary entries must:

- Describe directly observable visual properties.
- Exclude function, sound, touch-only texture, smell, taste, and contextual clues.
- State provenance accurately.
- Avoid presenting one feature set as universal.
- Preserve the learner-specific and educator-review principles.
- Avoid claims that the application diagnoses, assesses, or prescribes treatment for CVI.

New dictionary entries should include stable IDs, clear labels, concise visual descriptions, and explicit `visual_only` values. The generator currently requires two or three visual-only features per entry.

## Accessibility requirements

Preserve keyboard operation, visible focus, readable contrast, semantic controls, and responsive layouts. Test with keyboard-only navigation and, where possible, screen readers and magnification. Document any accessibility testing that was not possible.

## Security and privacy

- Never commit `.env`, API keys, tokens, or other secrets.
- Do not add telemetry or transmit learner data.
- Treat provider responses and generated SVG as untrusted.
- Do not weaken loopback binding or request-origin checks without a security design review.
- Follow [SECURITY.md](SECURITY.md) for vulnerability reports.

## Pull request expectations

A pull request should explain:
- The problem and intended outcome.
- Main implementation changes.
- Relevant screenshots only when they contain no sensitive information.
- Tests and validation performed.
- Known limitations and follow-up work.
- Whether dictionary/provenance/educational guidance changed.

## Style

Prefer clear, maintainable Python and browser JavaScript. Keep provider-specific code behind the existing adapter boundary. Avoid introducing dependencies without a concrete need; update `pyproject.toml` and documentation whenever dependencies or setup commands change.

## Project conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
