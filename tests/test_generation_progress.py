import unittest
from unittest.mock import patch

from salient_app import generation


class GenerationProgressTests(unittest.TestCase):
    def setUp(self):
        self.entry = {
            "id": "test-object",
            "label": "Test object",
            "image_brief": "A simple test object.",
            "visual_features": [
                {"id": "feature-one", "label": "Round top", "description": "A visibly round top.", "visual_only": True},
                {"id": "feature-two", "label": "Short base", "description": "A short, flat base.", "visual_only": True},
            ],
        }
        self.template = {
            "system_instruction": "Create an SVG.",
            "salient_feature_criteria": ["Use visible details."],
            "generation_rules": ["Return valid SVG."],
        }
        self.svg = b'<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10" fill="#ff3038"/></svg>'

    @patch.dict("os.environ", {"OPENAI_MODEL": "test-model"})
    @patch("salient_app.generation.cairosvg.svg2png", return_value=b"png")
    @patch("salient_app.generation._clean_svg")
    @patch("salient_app.generation._call_provider", return_value="<svg>model output</svg>")
    @patch("salient_app.generation._read_json")
    @patch("salient_app.generation.get_dictionary_entries")
    def test_reports_request_response_and_variant_events(
        self, get_entries, read_json, call_provider, clean_svg, render_png
    ):
        get_entries.return_value = [self.entry]
        read_json.return_value = self.template
        clean_svg.return_value = self.svg
        events = []
        def successful_call(provider, prompt, on_request=None):
            if on_request:
                on_request()
            return "<svg>model output</svg>"
        call_provider.side_effect = successful_call

        archive, manifest = generation.generate_feature_zip(
            "test-object", "chatgpt", progress_callback=events.append
        )

        self.assertTrue(archive)
        self.assertEqual(len(manifest["variants"]), 2)
        self.assertEqual(
            [event["type"] for event in events],
            [
                "request_started", "response_received", "preview_ready",
                "variant_complete", "variant_complete",
            ],
        )
        self.assertEqual(events[0]["provider"], "chatgpt")
        self.assertEqual(events[0]["model"], "test-model")
        self.assertEqual(events[0]["feature_label"], "Whole object and feature map")
        self.assertIn("features_to_trace", events[0]["prompt"])
        self.assertIn("object-art", events[0]["prompt"])
        self.assertEqual(events[1]["response_chars"], len("<svg>model output</svg>"))
        self.assertEqual(events[2]["type"], "preview_ready")
        self.assertIn("<svg", events[2]["svg"])
        call_provider.assert_called_once()
        self.assertEqual([event["feature_id"] for event in events[3:]], ["feature-one", "feature-two"])

    @patch("salient_app.generation._read_json")
    @patch("salient_app.generation.get_dictionary_entries")
    @patch("salient_app.generation._call_provider", side_effect=generation.GenerationError("Provider unavailable"))
    def test_reports_failed_request_after_request_started(self, call_provider, get_entries, read_json):
        get_entries.return_value = [self.entry]
        read_json.return_value = self.template
        events = []
        def failed_call(provider, prompt, on_request=None):
            if on_request:
                on_request()
            raise generation.GenerationError("Provider unavailable")
        call_provider.side_effect = failed_call

        with self.assertRaises(generation.GenerationError):
            generation.generate_feature_zip(
                "test-object", "ollama", progress_callback=events.append
            )

        self.assertEqual([event["type"] for event in events], ["request_started", "request_failed"])
        self.assertEqual(events[-1]["provider"], "ollama")
        self.assertIn("Provider unavailable", events[-1]["error"])


    def test_clean_svg_requires_complete_object_and_independent_feature_groups(self):
        svg = """<svg xmlns="http://www.w3.org/2000/svg">
          <g id="object-art"><rect x="10" y="10" width="100" height="100" fill="#d9b58c"/></g>
          <g id="feature-overlays">
            <g data-feature-id="feature-one" visibility="hidden"><path d="M10 10" stroke="#ff3038"/></g>
            <g data-feature-id="feature-two" visibility="hidden"><path d="M10 20" stroke="#ff3038"/></g>
          </g>
        </svg>"""
        cleaned = generation._clean_svg(svg, self.entry["visual_features"])
        root = generation.ET.fromstring(cleaned)
        self.assertIsNotNone(next((node for node in root.iter() if node.attrib.get("id") == "object-art"), None))
        groups = [node for node in root.iter() if node.attrib.get("data-feature-id")]
        self.assertEqual({node.attrib["data-feature-id"] for node in groups}, {"feature-one", "feature-two"})
        self.assertTrue(all(node.attrib.get("visibility") == "hidden" for node in groups))

    def test_feature_variant_shows_only_the_requested_feature(self):
        base = b"""<svg xmlns="http://www.w3.org/2000/svg">
          <g id="object-art"><rect width="100" height="100"/></g>
          <g id="feature-overlays">
            <g data-feature-id="feature-one" visibility="hidden"><path stroke="#ff3038"/></g>
            <g data-feature-id="feature-two" visibility="hidden"><path stroke="#ff3038"/></g>
          </g>
        </svg>"""
        variant = generation.ET.fromstring(generation._feature_variant(base, "feature-two"))
        groups = {node.attrib["data-feature-id"]: node for node in variant.iter() if node.attrib.get("data-feature-id")}
        self.assertEqual(groups["feature-one"].attrib["visibility"], "hidden")
        self.assertEqual(groups["feature-two"].attrib["visibility"], "visible")

    def test_clean_svg_rejects_missing_feature_trace(self):
        svg = """<svg xmlns="http://www.w3.org/2000/svg">
          <g id="object-art"><rect width="100" height="100" fill="#d9b58c"/></g>
          <g id="feature-overlays">
            <g data-feature-id="feature-one"><path d="M0 0" stroke="#ff3038"/></g>
          </g>
        </svg>"""
        with self.assertRaisesRegex(generation.GenerationError, "missing separately traceable feature groups"):
            generation._clean_svg(svg, self.entry["visual_features"])


if __name__ == "__main__":
    unittest.main()
