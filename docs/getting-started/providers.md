# Provider configuration

The application supports hosted and local text-capable model providers. In this implementation, every provider is asked to return SVG source code. CairoSVG converts validated SVG to PNG on the local machine.

!!! note "Choose your provider"
    You decide which provider account, API key, model, and billing arrangement to use. The application does not supply provider credentials or include hosted model usage in the project.

## Provider comparison

| App selection | Required environment variable | Default model | Request type |
|---|---|---|---|
| ChatGPT / OpenAI | `OPENAI_API_KEY` or `CHATGPT_API_KEY` | `gpt-4.1` | OpenAI Chat Completions |
| OpenRouter | `OPENROUTER_API_KEY` | `openai/gpt-4.1` | OpenAI-compatible chat completions |
| Claude | `ANTHROPIC_API_KEY` or `CLAUDE_API_KEY` | `claude-sonnet-4-5` | Anthropic Messages |
| Gemini | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | `gemini-2.5-pro` | Gemini generateContent |
| Ollama | No hosted key by default | `qwen2.5:14b` | Local Ollama chat API |

Model identifiers and endpoint defaults are implementation defaults and may change. Override them in `.env` where supported.

## Environment variables

The complete template is [`.env.example`](https://github.com/mrhunsaker/Salient-features-for-CVI/blob/main/.env.example). Common settings:

```dotenv
DEFAULT_AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5-coder:latest

OPENAI_API_KEY=
OPENROUTER_API_KEY=
ANTHROPIC_API_KEY=
GEMINI_API_KEY=
```

Provider-specific model overrides:

```dotenv
OPENAI_MODEL=gpt-4.1
OPENROUTER_MODEL=openai/gpt-4.1
CLAUDE_MODEL=claude-sonnet-4-5
GEMINI_MODEL=gemini-2.5-pro
```

Only populate credentials for providers you intend to use. Restart the local server after editing `.env`.

## Ollama on CPU

Ollama runs models locally and can use CPU inference. For SVG tasks, favor instruction-following and code-generation models rather than image diffusion models: the model is producing vector markup, not pixels.

Candidate models to benchmark:

| Model | Intended role | Suggested hardware starting point |
|---|---|---|
| `qwen2.5-coder:7b` | First model to test for structured SVG output | 16 GB RAM recommended |
| `qwen3:8b` | General instruction-following comparison | 16 GB RAM recommended |
| `gemma3:4b` | Lower-memory baseline | 8–16 GB RAM |
| `qwen2.5-coder:14b` | Larger code-oriented candidate | 24–32 GB RAM recommended |

These are practical planning estimates, not guaranteed minimums. Actual memory and speed depend on quantization, context length, CPU, memory bandwidth, and other running applications. CPU-only generation can be slow.

Example:

```bash
ollama pull qwen2.5-coder:7b
```

Then set:

```dotenv
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5-coder:7b
DEFAULT_AI_PROVIDER=ollama
```

Start Ollama before launching the app. The app checks the local Ollama tags endpoint to determine whether the service is reachable. The model must already be pulled.

## Credentials and cost

- A ChatGPT web subscription is not an OpenAI API key. The ChatGPT option requires a credential accepted by the OpenAI API.
- Hosted provider calls may incur charges under the provider's account and pricing.
- Each object currently makes one generation request per feature (two or three requests for a valid dictionary entry).
- Ollama inference is local, but still consumes local compute, memory, and electricity.
- API keys are loaded by the local Python process and are not returned by `/api/config` or sent to browser JavaScript.

See [Security model](../architecture/security.md) for credential handling and local-server boundaries.


## Confirming provider requests

The **LLM request activity** panel appears below the Generate button. It records each feature request independently and is the same for Ollama and hosted providers.

- **Request initiated** shows the provider, model, feature, and prompt character count. Expand **View exact prompt sent** to inspect the complete prompt text.
- **Provider response received** confirms that the selected endpoint returned a response that the app could parse. The event includes the returned SVG text length.
- **Provider request failed** shows connection errors, HTTP errors, or provider-side failures. A failed request is not reported as a successful response.
- **Feature image prepared** confirms that SVG validation and local PNG rendering completed for that feature.

The request event is logged immediately before the provider call; the response event is logged only after the response is received. The browser polls a local generation-job endpoint while the request runs, so the activity log updates without waiting for the ZIP to finish. The log and full prompt text are kept in memory for the current app session only; they are not saved as a permanent audit trail. API keys and authorization headers are never included in the activity log.

For Ollama, the log explicitly identifies **Ollama**, the configured model (for example, `qwen2.5-coder:7b`), and the feature sent to the local endpoint. This confirms the app attempted the local request and, when the response event appears, that the endpoint responded.


## Idle start and visible processing

The browser opens with an empty preview; it does not select the shell or send an image-generation prompt on page load. Loading the local dictionary and provider configuration is not an LLM request. Choose an approved object, then use **Generate images and download ZIP** directly below the preview canvas.

After the request is dispatched, the activity panel shows a pulsing processing indicator and identifies the provider, model, and feature while it waits for the response. With the supplied local configuration, the provider selector defaults to Ollama and displays the configured `OLLAMA_MODEL` value (currently expected to be `qwen2.5-coder:latest`). The ZIP is handed to the browser as a normal download response.
