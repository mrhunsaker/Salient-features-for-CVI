# Salient Features Studio for CVI

An accessible, local-first visual teaching tool for exploring salient visual features. The interface is JavaScript (HTML/CSS/JS); a small Python standard-library server provides the local launcher and Windows packaging entry point.

## Run with uv

Install [uv](https://docs.astral.sh/uv/) and Python 3.10 or newer. From the repository root:

```bash
uv run serve --open
```

This starts the local application at `http://127.0.0.1:8765` and opens the default browser. Stop it with Ctrl+C. To use another port, run `uv run serve --open --port 9000`.

## Features

- Select familiar demonstration objects (shell, train, cat, mug).
- Toggle two or three visual-feature outlines independently.
- Upload a PNG, JPEG, WebP, or GIF and draw individualized feature traces with mouse, touch, or stylus.
- Export a 2000 × 1400 PNG with a solid black background, either with the selected outlines or as an unoutlined object preview.
- Responsive Cappuccino Mocha interface with keyboard focus indicators, semantic headings, labelled controls, live status announcements, and screen-reader descriptions.
- A notes field reserves space for the future prompt-driven object-list workflow. No AI provider or prompt-generation service is connected yet.

## Windows executable (PyInstaller)

```powershell
uv pip install pyinstaller
uv run pyinstaller --clean --noconfirm SalientFeatures.spec
```

The executable is created at `dist/SalientFeaturesStudio.exe`. It runs a local web server and opens the browser when launched. Keep the `dist` build output; PyInstaller bundles the static web assets into the executable.

## Accessibility and teaching approach

The PCVIS article *Salient Features and Comparative Thought* describes salient visual features as defining visual elements that distinguish a target, and recommends beginning with familiar objects and a small number of visual details. It distinguishes visual features from function, sound, and touch. Feature selection is individualized; the sample outlines in this app are illustrative teaching examples, not a universal or diagnostic feature set.

Reference: https://pcvis.vision/educators-and-therapists/salient-features-and-comparative-thought/

## Current scope and next integration

The demonstration library uses hand-authored SVG examples. Uploaded images require an educator or caregiver to trace and name features. The future prompt-driven list generation is not yet connected to a language model or image-analysis service. Generated feature suggestions should be reviewed and edited by the educator before use.
