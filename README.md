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
- Import candidate object lists from JSON produced using `prompts/generate_stimuli.json`; imported candidates appear in the object selector.
- Toggle two or three visual-feature descriptions independently.
- Upload a PNG, JPEG, WebP, or GIF and draw individualized feature traces with mouse, touch, stylus, or keyboard.
- Export a 2000 × 1400 PNG with a solid black background, with selected outlines or as an unoutlined object preview.
- Responsive Cappuccino Mocha interface with keyboard focus indicators, semantic headings, labelled controls, live status announcements, and screen-reader descriptions.
- Imported text features are not automatically drawn: upload the corresponding object image, verify each candidate feature, and trace its outline. The application does not connect to an LLM or image-analysis service.

## Dictionary and controlled generation prompt

- `data/salient_features_dictionary.json` stores the dictionary metadata, teaching constraints, review requirements, and the app's starter examples in a structured format.
- `prompts/generate_stimuli.json` defines the reusable LLM instruction, input contract, strict JSON output schema, and validation/rejection rules for future additions.
- Generated items must contain 2–3 directly observable visual features, each marked `visual_only: true`. Import is not educator approval; candidate features require review and individualization.

### Source provenance limitation

The supplied [Salient Features Collaborative site](https://cvicollaborative.wixsite.com/salientfeatures) exposes its introduction and About page through text extraction. The About page states that the dictionary is based on the work and ideas of Christine Roman-Lantzy and emphasizes that there is no single universally correct feature set; instruction should be individualized. However, the actual interactive dictionary entries were not exposed by the accessible page extraction during this implementation. Accordingly, the JSON file explicitly marks its source extraction as **partial**. The four object entries currently included are app-authored illustrative starter examples, not a claimed verbatim or complete copy of the Collaborative's dictionary. Replace or extend them with verified entries if the interactive dictionary can be exported or supplied in an accessible format.

Reference: [About this Salient Features Dictionary](https://cvicollaborative.wixsite.com/salientfeatures/about-the-salient-features-dictiona)

## Teaching and feature-selection guardrails

A salient feature is a defining visual element that helps distinguish a target. Prefer familiar objects and a small set of clear visual details. Include visible shape, contour, parts, arrangement, or a genuinely discriminative visible pattern. Exclude function, purpose, sound, touch, smell, taste, and contextual clues. Do not assume a feature set is universal: select details that are visible in the chosen image and useful for the individual learner. Educator review is required.

The [PCVIS article, *Salient Features and Comparative Thought*](https://pcvis.vision/educators-and-therapists/salient-features-and-comparative-thought/) provides additional teaching context.

## Windows executable (PyInstaller)

```powershell
uv pip install pyinstaller
uv run pyinstaller --clean --noconfirm SalientFeatures.spec
```

The executable is created at `dist/SalientFeaturesStudio.exe`. It runs a local web server and opens the browser when launched. Keep the `dist` build output; PyInstaller bundles the static web assets into the executable.

## Current scope

The JSON import makes future prompt-generated lists usable without editing application source. It does not generate images, infer image coordinates, or call an LLM. Uploaded images require an educator or caregiver to identify and trace salient features. Browser, screen-reader, magnifier, and Windows executable testing remain to be completed on target systems.
