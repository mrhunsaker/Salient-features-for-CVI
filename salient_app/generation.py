from __future__ import annotations

import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable
from xml.etree import ElementTree as ET

import cairosvg

from salient_app.database import get_approved_entries, initialize_database

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
DICTIONARY_PATH = ROOT / "data" / "salient_features_dictionary.json"
PROMPT_PATH = ROOT / "prompts" / "generate_image.json"

PROVIDERS = {
    "chatgpt": {"env_key": "OPENAI_API_KEY", "model_env": "OPENAI_MODEL", "default_model": "gpt-4.1"},
    "openrouter": {"env_key": "OPENROUTER_API_KEY", "model_env": "OPENROUTER_MODEL", "default_model": "openai/gpt-4.1"},
    "claude": {"env_key": "ANTHROPIC_API_KEY", "model_env": "CLAUDE_MODEL", "default_model": "claude-sonnet-4-5"},
    "gemini": {"env_key": "GEMINI_API_KEY", "model_env": "GEMINI_MODEL", "default_model": "gemini-2.5-pro"},
    "ollama": {"env_key": None, "model_env": "OLLAMA_MODEL", "default_model": "qwen2.5-coder:latest"},
}


class GenerationError(Exception):
    pass


def _read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def get_dictionary_entries() -> list[dict]:
    # SQLite is the runtime source of truth; only approved records reach generation.
    initialize_database(DICTIONARY_PATH)
    return get_approved_entries()


def provider_status() -> dict:
    status = {}
    for name, config in PROVIDERS.items():
        aliases = {"chatgpt": ("OPENAI_API_KEY", "CHATGPT_API_KEY"), "claude": ("ANTHROPIC_API_KEY", "CLAUDE_API_KEY"), "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY")}
        key_names = aliases.get(name, (config["env_key"],)) if config["env_key"] else ()
        key = next((os.getenv(key_name) for key_name in key_names if os.getenv(key_name)), "")
        configured = bool(key) if config["env_key"] else False
        if not config["env_key"]:
            try:
                with urllib.request.urlopen(os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/") + "/api/tags", timeout=1.5):
                    configured = True
            except Exception:
                configured = False
        status[name] = {
            "configured": configured,
            "model": os.getenv(config["model_env"], config["default_model"]),
            "credential_label": config["env_key"] or "Local Ollama endpoint",
        }
    return status


def _request_json(url: str, headers: dict, payload: dict, on_request: Callable[[], None] | None = None) -> dict:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={**headers, "Content-Type": "application/json"}, method="POST")
    try:
        if on_request:
            on_request()
        with urllib.request.urlopen(request, timeout=180) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1200]
        raise GenerationError(f"Provider returned HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise GenerationError(f"Could not reach AI provider: {exc}") from exc


def _extract_text(provider: str, data: dict) -> str:
    try:
        if provider in ("chatgpt", "openrouter"):
            return data["choices"][0]["message"]["content"]
        if provider == "claude":
            return "".join(part.get("text", "") for part in data["content"] if part.get("type") == "text")
        if provider == "gemini":
            return "".join(part.get("text", "") for part in data["candidates"][0]["content"]["parts"])
        if provider == "ollama":
            return data["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise GenerationError("The provider response did not contain a text SVG result.") from exc
    raise GenerationError("Unsupported AI provider.")


def _call_provider(provider: str, prompt: str, on_request: Callable[[], None] | None = None) -> str:
    config = PROVIDERS[provider]
    model = os.getenv(config["model_env"], config["default_model"])
    if provider == "chatgpt":
        key = os.getenv("OPENAI_API_KEY") or os.getenv("CHATGPT_API_KEY")
        if not key:
            raise GenerationError("OPENAI_API_KEY is missing from .env.")
        data = _request_json("https://api.openai.com/v1/chat/completions",
            {"Authorization": f"Bearer {key}"}, {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}, on_request=on_request)
    elif provider == "openrouter":
        key = os.getenv("OPENROUTER_API_KEY")
        if not key:
            raise GenerationError("OPENROUTER_API_KEY is missing from .env.")
        data = _request_json("https://openrouter.ai/api/v1/chat/completions",
            {"Authorization": f"Bearer {key}", "HTTP-Referer": "http://127.0.0.1:8765", "X-Title": "Salient Features Studio"},
            {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}, on_request=on_request)
    elif provider == "claude":
        key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY")
        if not key:
            raise GenerationError("ANTHROPIC_API_KEY is missing from .env.")
        data = _request_json("https://api.anthropic.com/v1/messages",
            {"x-api-key": key, "anthropic-version": "2023-06-01"},
            {"model": model, "max_tokens": 7000, "temperature": 0.2, "messages": [{"role": "user", "content": prompt}]}, on_request=on_request)
    elif provider == "gemini":
        key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise GenerationError("GEMINI_API_KEY is missing from .env.")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        data = _request_json(url, {}, {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.2, "maxOutputTokens": 7000}}, on_request=on_request)
    else:
        base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        data = _request_json(base + "/api/chat", {},
            {"model": model, "stream": False, "messages": [{"role": "user", "content": prompt}], "options": {"temperature": 0.2}}, on_request=on_request)
    return _extract_text(provider, data)


def _build_prompt(template: dict, entry: dict, feature: dict) -> str:
    rules = "\n".join(f"- {rule}" for rule in template["generation_rules"])
    feature_criteria = "\n".join(
        f"- {rule}" for rule in template.get("salient_feature_criteria", [])
    )
    all_features = "; ".join(item["label"] for item in entry["visual_features"])
    brief = entry.get("image_brief", f"Create a clear, recognizable illustration of one {entry['label']}.")
    request = {
        "object_name": entry["label"],
        "object_visual_brief": brief,
        "feature_id": feature["id"],
        "feature_label": feature["label"],
        "feature_description": feature.get("description", feature["label"]),
        "all_features_for_context": all_features,
        "variant_instruction": "Use the same base object design for the family of variants. Outline only the requested feature in this image."
    }
    return (
        template["system_instruction"]
        + "\n\nSalient-feature quality criteria (apply as visual-rendering safeguards; do not reselect the feature):\n"
        + feature_criteria
        + "\n\nGeneration constraints:\n"
        + rules
        + "\n\nStimulus request (JSON):\n"
        + json.dumps(request, ensure_ascii=False, indent=2)
    )


def _clean_svg(raw: str) -> bytes:
    raw = raw.strip()
    raw = re.sub(r"^\x60{3}(?:svg|xml)?\s*", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\s*\x60{3}$", "", raw)
    start = raw.find("<svg")
    end = raw.rfind("</svg>")
    if start < 0 or end < 0:
        raise GenerationError("The model did not return a complete SVG document.")
    raw = raw[start:end + 6]
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise GenerationError(f"The model returned invalid SVG/XML: {exc}") from exc
    if root.tag.split("}")[-1] != "svg":
        raise GenerationError("The model output root element is not SVG.")
    root.set("xmlns", "http://www.w3.org/2000/svg")
    root.set("width", "1000")
    root.set("height", "700")
    root.set("viewBox", "0 0 1000 700")
    forbidden = {"script", "style", "foreignObject", "iframe", "audio", "video", "image", "filter", "animate", "set"}
    for parent in root.iter():
        for child in list(parent):
            if child.tag.split("}")[-1] in forbidden:
                parent.remove(child)
        for attr in list(parent.attrib):
            name = attr.lower()
            value = parent.attrib[attr].strip().lower()
            if name.startswith("on") or (name.endswith("href") and not value.startswith("#")):
                del parent.attrib[attr]
            if "url(" in value and not value.startswith("url(#"):
                del parent.attrib[attr]
    if any(node.tag.split("}")[-1] == "text" for node in root.iter()):
        raise GenerationError("SVG contains text labels; image prompt requires no text.")
    # Enforce a true solid-black canvas rather than trusting the model's background.
    bg = ET.Element("{http://www.w3.org/2000/svg}rect", {"x":"0","y":"0","width":"1000","height":"700","fill":"#000000"})
    root.insert(0, bg)
    serialized = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    if b"#ff3038" not in serialized.lower():
        raise GenerationError("SVG is missing the required red feature highlight (#ff3038).")
    return serialized


def generate_feature_zip(object_id: str, provider: str, progress_callback: Callable[[dict], None] | None = None) -> tuple[bytes, dict]:
    if provider not in PROVIDERS:
        raise GenerationError("Unknown provider.")
    entries = get_dictionary_entries()
    entry = next((item for item in entries if item["id"] == object_id), None)
    if not entry:
        raise GenerationError("Select an object from the approved dictionary.")
    features = entry.get("visual_features", [])
    if not 2 <= len(features) <= 3 or any(item.get("visual_only") is not True for item in features):
        raise GenerationError("This dictionary entry must have 2–3 reviewed visual-only features before generation.")
    template = _read_json(PROMPT_PATH)
    archive = io.BytesIO()
    manifest = {"object_id": object_id, "object_name": entry["label"], "provider": provider, "variants": []}
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for index, feature in enumerate(features, start=1):
            prompt = _build_prompt(template, entry, feature)
            model = os.getenv(PROVIDERS[provider]["model_env"], PROVIDERS[provider]["default_model"])
            def report_request_started():
                if progress_callback:
                    progress_callback({
                        "type": "request_started", "provider": provider, "model": model,
                        "object_name": entry["label"], "feature_id": feature["id"],
                        "feature_label": feature["label"], "prompt_chars": len(prompt),
                        "prompt": prompt,
                    })
            try:
                raw_svg = _call_provider(provider, prompt, on_request=report_request_started)
            except Exception as exc:
                if progress_callback:
                    progress_callback({
                        "type": "request_failed", "provider": provider, "model": model,
                        "feature_id": feature["id"], "feature_label": feature["label"],
                        "error": str(exc),
                    })
                raise
            if progress_callback:
                progress_callback({
                    "type": "response_received", "provider": provider, "model": model,
                    "feature_id": feature["id"], "feature_label": feature["label"],
                    "response_chars": len(raw_svg),
                })
            svg = _clean_svg(raw_svg)
            png = cairosvg.svg2png(bytestring=svg, output_width=2000, output_height=1400)
            safe_object = re.sub(r"[^a-z0-9-]+", "-", object_id.lower()).strip("-")
            safe_feature = re.sub(r"[^a-z0-9-]+", "-", feature["id"].lower()).strip("-")
            stem = f"{safe_object}/{index:02d}-{safe_feature}"
            bundle.writestr(stem + ".svg", svg)
            bundle.writestr(stem + ".png", png)
            if progress_callback:
                progress_callback({
                    "type": "variant_complete", "provider": provider, "model": model,
                    "feature_id": feature["id"], "feature_label": feature["label"],
                })
            manifest["variants"].append({"feature_id": feature["id"], "feature_label": feature["label"], "svg": stem + ".svg", "png": stem + ".png"})
        bundle.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
    return archive.getvalue(), manifest
