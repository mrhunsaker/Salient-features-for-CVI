# Security Policy

## Supported versions

Security fixes are prioritized for the latest development version on the default branch. Older releases may not receive security updates.

## Reporting a vulnerability

**Please do not report exploitable vulnerabilities in public issues, pull requests, discussions, or screenshots.**

Use GitHub's private vulnerability reporting for this repository:

1. Open the repository's **Security** tab.
2. Select **Report a vulnerability** (if private vulnerability reporting is enabled).
3. Provide a concise description, affected commit or version, impact, and safe reproduction steps.

If private reporting is unavailable, contact the repository maintainer through the contact options on the GitHub profile and request a private security-reporting channel. Do not include credentials, personal learner data, or live exploit payloads in a public report.

## What to include

- Affected version, commit, operating system, and Python version.
- Impact and plausible attack scenario.
- Minimal reproduction steps or a proof of concept that does not expose real data.
- Any suggested mitigation.

## Response expectations

The maintainer will acknowledge reports as reasonably practicable, assess severity and reproducibility, and coordinate a fix and disclosure timeline with the reporter. No fixed response-time SLA is currently offered.

## Security considerations specific to this app

- Keep `.env` private. Rotate exposed provider credentials immediately.
- The local HTTP server is intended to bind to loopback only.
- Do not expose the server to a LAN or public network without authentication and a security review.
- Model-generated SVG is untrusted input. Sanitization is defense in depth, not a complete sandbox.
- Hosted providers receive the prompt content required for generation. Do not submit identifiable learner records, student photographs, or other sensitive information.
- Provider API keys may incur charges. Apply provider-side limits and monitor usage.

## Scope

This policy covers vulnerabilities in this repository's code and documentation. Issues in third-party providers, Ollama, Python, uv, CairoSVG, or operating systems should be reported to their respective maintainers as well.
