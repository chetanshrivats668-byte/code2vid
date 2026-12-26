"""Integration tests for scripts/qa_check.py (what it must detect and what it must not)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QA = ROOT / "scripts" / "qa_check.py"
RENDER = ROOT / "scripts" / "render_html.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def qa(fixture: str, *extra: str, width: int = 1080, height: int = 1350) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(QA), "--html", str(FIXTURES / fixture),
         "--width", str(width), "--height", str(height), "--quiet", *extra],
        capture_output=True, text=True, timeout=300)


class TestQaDetection(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix="code2vid_qa_"))

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_clean_scene_passes(self) -> None:
        proc = qa("clean.html")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("PASS", proc.stdout)

    def test_clipped_text_is_p0(self) -> None:
        proc = qa("clipped.html")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("P0 text-clipped", proc.stdout)

    def test_overlapping_text_is_p1(self) -> None:
        proc = qa("overlap.html")
        self.assertIn("P1 text-overlap", proc.stdout)
        self.assertEqual(proc.returncode, 0)  # P1 only, no --strict

    def test_overlap_fails_under_strict(self) -> None:
        proc = qa("overlap.html", "--strict")
        self.assertEqual(proc.returncode, 1)

    def test_low_contrast_is_measured(self) -> None:
        proc = qa("lowcontrast.html")
        self.assertIn("P1 low-contrast", proc.stdout)
        self.assertIn("needs 3.0:1", proc.stdout)

    def test_js_error_is_p0(self) -> None:
        proc = qa("broken.html")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("P0 js-error", proc.stdout)

    def test_external_asset_is_blocked_and_reported(self) -> None:
        proc = qa("external.html")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("network-blocked", proc.stdout)
        self.assertIn("missing-asset", proc.stdout)

    def test_json_report_shape(self) -> None:
        proc = qa("clipped.html", "--json")
        data = json.loads(proc.stdout)
        self.assertFalse(data["ok"])
        self.assertEqual(data["summary"]["P0"], 1)
        self.assertTrue(any(i["code"] == "text-clipped" for i in data["issues"]))
        self.assertTrue(all("fix" not in i for i in data["issues"]))

    def test_video_sampling_detects_motion(self) -> None:
        proc = qa("video.html", "--duration", "2", "--samples", "4", width=1080, height=1920)
        self.assertNotIn("nothing-moves", proc.stdout)
        self.assertNotIn("not-deterministic", proc.stdout)

    def test_static_page_reports_nothing_moves(self) -> None:
        proc = qa("no-seek.html", "--times", "0,1,2")
        self.assertIn("P0 nothing-moves", proc.stdout)

    def test_output_file_checks(self) -> None:
        out = self.tmp / "clean.png"
        render = subprocess.run(
            [sys.executable, str(RENDER), "--html", str(FIXTURES / "clean.html"),
             "--out", str(out), "--width", "1080", "--height", "1350", "--scale", "1"],
            capture_output=True, text=True, timeout=300)
        self.assertEqual(render.returncode, 0, render.stderr)
        proc = qa("clean.html", "--out", str(out), "--json")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(any("still 1080x1350px" in n for n in data["notes"]))

    def test_missing_output_is_reported(self) -> None:
        proc = qa("clean.html", "--out", str(self.tmp / "does-not-exist.png"))
        self.assertEqual(proc.returncode, 1)
        self.assertIn("missing-output", proc.stdout)


if __name__ == "__main__":
    unittest.main()
