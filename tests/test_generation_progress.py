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
                "request_started", "response_received", "variant_complete",
                "request_started", "response_received", "variant_complete",
            ],
        )
        self.assertEqual(events[0]["provider"], "chatgpt")
        self.assertEqual(events[0]["model"], "test-model")
        self.assertEqual(events[0]["feature_label"], "Round top")
        self.assertIn("Stimulus request (JSON)", events[0]["prompt"])
        self.assertEqual(events[1]["response_chars"], len("<svg>model output</svg>"))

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


if __name__ == "__main__":
    unittest.main()
