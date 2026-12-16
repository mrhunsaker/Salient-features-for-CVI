# Frequently asked questions

## Does the app generate images using the provider's native image model?

No. The current shared provider integration asks a text-capable model to write SVG markup. The local app validates the SVG and converts it to PNG. This keeps the output pipeline consistent across providers, including Ollama, but it is not equivalent to using a provider's proprietary image-generation endpoint.

## Can Ollama run without a GPU?

Yes, Ollama can run models using CPU inference. Smaller models are more practical on lower-memory machines, but generation may be slow. See [Ollama CPU model candidates](../getting-started/providers.md#ollama-on-cpu).

## Why are there multiple images for one object?

The app creates one variant for each dictionary feature. Each variant highlights one feature and is intended to keep other aspects of the illustration stable.

## Why do the variants sometimes look different?

They are separate model calls. The prompt asks the model to preserve pose, scale, palette, and composition, but the application does not currently generate a shared base image and edit it. Review the family of images for consistency.

## Can I add more objects?

Yes. Edit the dictionary JSON, add stable object and feature identifiers, and ensure there are two or three visual-only features. Follow the data model and educator-review guidance before using the new entry.

## Does the app contain the complete source dictionary?

No. The current dictionary extraction is partial. Some entries are app-authored examples, and some are source-linked examples. The provenance is recorded in the JSON and described in the [salient features guide](../concepts/salient-features.md).

## Where are generated files saved?

The app returns a ZIP download to the browser. It does not automatically add generated images to the repository.

## Is the application a clinical tool?

No. It is an educational stimulus-authoring aid. It does not diagnose CVI, assess a learner, or prescribe an intervention.
