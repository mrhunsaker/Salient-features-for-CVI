# Security model

## Threat model

The application runs on the user's computer and sends prompts to a selected model provider. Relevant risks include accidental credential disclosure, cross-origin requests to the local service, untrusted SVG returned by a model, malicious dictionary content, and accidental exposure of the local server to a network.

## Credential handling

- Store credentials in the root `.env` file.
- `.env` is excluded from version control; `.env.example` contains blank placeholders.
- The Python server loads environment values at startup.
- The browser receives only provider configuration status and model identifiers.
- Do not log, screenshot, commit, or paste API keys into issues or pull requests.
- Rotate a credential immediately if it is exposed.

The app cannot protect a credential from malware or other processes running under the same operating-system account. Use normal device security practices.

## Local network boundary

The server binds to `127.0.0.1`. It is intended for local use, not as a shared network service. The generation endpoint checks an Origin header when present and allows the local host/port combinations used by the app.

This is not a substitute for authentication. Do not change the bind address to `0.0.0.0` or expose the server through a reverse proxy without adding a threat-appropriate authentication and authorization design.

## Untrusted model output

Model output is untrusted input. The current SVG processing pipeline parses XML, constrains the root and canvas, removes active or unsupported elements, strips event handlers and external references, rejects text labels, adds a black background, and checks for the required red color before rendering.

This sanitizer is intentionally restrictive. It can remove legitimate visual effects as well as unsafe content. It does not guarantee semantic correctness, and it should not be described as a complete SVG security sandbox.

## Provider data handling

When a hosted provider is selected, the object name, feature description, prompt template, and generation instructions are sent to that provider. Do not include personally identifiable learner information, student records, photographs of learners, or other sensitive data in prompts.

Provider retention, training, and billing practices are governed by the provider's own terms and account settings. Review those terms before use.

## Operational recommendations

- Use a dedicated API key with only the permissions needed.
- Apply provider spending limits where available.
- Keep Ollama bound to the local machine unless you have a deliberate secured deployment.
- Keep Python, uv, Ollama, and dependencies updated.
- Review generated files before opening them in other applications or distributing them.
- Report suspected vulnerabilities privately using the process in the [repository security policy](https://github.com/mrhunsaker/Salient-features-for-CVI/blob/main/SECURITY.md).

## Known limitations

The application is currently a local educational tool and has not undergone a formal security audit or penetration test. SVG sanitization and same-origin checks reduce risk but do not constitute a security certification.
