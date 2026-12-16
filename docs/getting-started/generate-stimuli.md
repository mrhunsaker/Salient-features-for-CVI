# Generate and review stimuli

## What is generated

For an object with three approved visual features, the application makes three independent model requests. Each request asks for a depiction of the same object and emphasizes one target feature with a thick red outline (`#ff3038`). The SVG is then converted to a 2000 × 1400 PNG.

The ZIP includes both formats and a manifest. SVG is the editable vector source; PNG is a convenient raster copy.

## Workflow

1. Select a dictionary object.
2. Select a configured provider.
3. Submit the generation request.
4. Wait for all feature variants to finish.
5. Extract the ZIP.
6. Compare variants side by side.
7. Review object identity, feature visibility, outline placement, and consistency.
8. Revise the dictionary or regenerate if the result is unsuitable.
9. Approve only the reviewed set for instructional use.

## Review checklist

- [ ] The object is recognizable and matches the intended target.
- [ ] The requested feature is visible in the depicted object.
- [ ] The red outline encloses or follows the intended feature.
- [ ] No unrelated object part is highlighted.
- [ ] The image has no labels or explanatory text.
- [ ] The black background and high-contrast treatment are appropriate for the learner.
- [ ] The object pose, scale, palette, and composition are sufficiently consistent across variants.
- [ ] No feature depends on function, sound, touch, smell, taste, or surrounding context.
- [ ] The educator has considered the learner's visual access and instructional objective.

## Interpreting consistency

The prompt instructs the model to preserve object pose, scale, palette, and composition. Each feature image is nevertheless generated in a separate model call. The application does not currently lock a shared source image or use image editing to isolate a feature. Differences between variants are therefore possible and must be evaluated.

## Manifest

The manifest records the object identifier and name, provider, and each feature's identifier, label, SVG path, and PNG path. It is intended to make archives easier to inspect and process.

## Failure behavior

A generation run fails if the model response cannot be extracted as complete SVG, XML parsing fails, prohibited SVG content is encountered/removed, text labels remain, or the required red highlight is absent. A failure should be treated as a failed stimulus—not as a valid image that can be used without review.
