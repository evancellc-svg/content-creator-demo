import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import lint_composition as lint


def run_lint(files: dict) -> list:
    """Write {name: text} into a temp src dir and return lint failures."""
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)
        for name, text in files.items():
            (src / name).write_text(text, encoding="utf-8")
        lint.check_dir(src, failures)
    return failures


CLEAN = """
import { DrawnArrow } from "./DrawnArrow";
export const Chart = ({ progress }: { progress: number }) => (
  <svg>
    <DrawnArrow points={[[0, 0], [10, 10]]} progress={progress} color="#34D399" />
  </svg>
);
"""

ARROW = "export const DrawnArrow = () => null;\n"


class TestLintComposition(unittest.TestCase):
    def test_clean_composition_passes(self):
        self.assertEqual(run_lint({"Chart.tsx": CLEAN, "DrawnArrow.tsx": ARROW}), [])

    def test_stationed_head_fails_c1(self):
        bad = """
        export const Chart = ({ progress }: { progress: number }) => (
          <svg>
            <polyline points="0,0 10,10" strokeDasharray={1} strokeDashoffset={1 - progress} />
            <polygon points="10,10 0,4 0,16" opacity={progress} />
          </svg>
        );
        """
        failures = run_lint({"Chart.tsx": bad, "DrawnArrow.tsx": ARROW})
        self.assertTrue(any("C1" in f for f in failures), failures)

    def test_drawn_line_without_arrow_fails_c2(self):
        bad = """
        export const Chart = ({ progress }: { progress: number }) => (
          <svg>
            <polyline points="0,0 10,10" strokeDasharray={1} strokeDashoffset={1 - progress} />
          </svg>
        );
        """
        failures = run_lint({"Chart.tsx": bad})
        self.assertTrue(any("C2" in f for f in failures), failures)

    def test_missing_arrow_component_fails_c2(self):
        failures = run_lint({"Chart.tsx": CLEAN})
        self.assertTrue(any("C2" in f for f in failures), failures)

    def test_remote_image_fails_c3(self):
        bad = 'export const Pic = () => <img src="https://example.com/x.png" />;\n'
        failures = run_lint({"Pic.tsx": bad})
        self.assertTrue(any("C3" in f for f in failures), failures)

    def test_color_emoji_fails_c4(self):
        bad = 'export const Label = () => <div>{"\U0001F600"}</div>;\n'
        failures = run_lint({"Label.tsx": bad})
        self.assertTrue(any("C4" in f for f in failures), failures)

    def test_geometric_glyph_is_not_emoji(self):
        ok = 'export const Label = () => <div>{"\u25B2"}</div>;\n'
        self.assertEqual(run_lint({"Label.tsx": ok}), [])


if __name__ == "__main__":
    unittest.main()
