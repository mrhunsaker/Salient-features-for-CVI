import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class IdleGenerationUiTests(unittest.TestCase):
    def test_initial_preview_is_empty_and_generation_controls_are_beside_canvas(self):
        html = (ROOT / "salient_app" / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<option value="" disabled selected>Choose an approved object…</option>', html)
        self.assertIn('<h2 id="preview-title">No object selected</h2>', html)
        self.assertIn('id="svg-title">Empty object preview</title>', html)
        preview = html.index('<section class="preview-column"')
        controls = html.index('<section class="generation-controls"')
        footer = html.index('<div class="preview-footer">', controls)
        self.assertLess(preview, controls)
        self.assertLess(controls, footer)
        self.assertNotIn('<option value="shell">Shell</option>', html)

    def test_page_initialization_does_not_start_generation_or_load_shell(self):
        script = (ROOT / "salient_app" / "static" / "app.js").read_text(encoding="utf-8")
        init_start = script.index("async function initializeGeneration()")
        init_end = script.index("function appendGenerationEvent", init_start)
        initializer = script[init_start:init_end]
        self.assertNotIn('fetch("/api/generate"', initializer)
        self.assertNotIn('loadObject("shell")', script)
        self.assertIn('initializeGeneration();', script)


if __name__ == "__main__":
    unittest.main()
