"""Integration tests for scripts/render_html.py (CLI contract, outputs, errors).

Run with:  python -m unittest discover -s tests -v
Requires Playwright + a Chrome/Edge install + ffmpeg, like the renderer itself.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RENDER = ROOT / "scripts" / "render_html.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
HAS_FFMPEG = shutil.which("ffmpeg") is not None


def run(args: list[str], timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(RENDER), *args],
                          capture_output=True, text=True, timeout=timeout)


class RendererTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix="code2vid_tests_"))

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def out(self, name: str) -> str:
        return str(self.tmp / name)


class TestCli(RendererTestCase):
    def test_version(self) -> None:
        proc = run(["--version"])
        self.assertEqual(proc.returncode, 0)
        self.assertIn("code2vid", proc.stdout)

    def test_help_lists_new_flags(self) -> None:
        proc = run(["--help"])
        self.assertEqual(proc.returncode, 0)
        for flag in ("--mode", "--workers", "--motion-blur", "--supersample", "--cache-dir",
                     "--key-frames", "--metadata", "--allow-net", "--strict"):
            self.assertIn(flag, proc.stdout)

    def test_bad_extension_is_usage_error(self) -> None:
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", self.out("x.txt"),
                    "--width", "320", "--height", "240"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("E_BAD_ARGS", proc.stderr)

    def test_missing_html_is_usage_error(self) -> None:
        proc = run(["--html", str(FIXTURES / "nope.html"), "--out", self.out("x.png"),
                    "--width", "320", "--height", "240"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("E_BAD_ARGS", proc.stderr)

    def test_video_requires_duration(self) -> None:
        proc = run(["--html", str(FIXTURES / "video.html"), "--out", self.out("x.mp4"),
                    "--width", "320", "--height", "240"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--duration", proc.stderr)

    def test_video_rejects_odd_dimensions(self) -> None:
        proc = run(["--html", str(FIXTURES / "video.html"), "--out", self.out("x.mp4"),
                    "--width", "321", "--height", "240", "--duration", "0.5"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("even dimensions", proc.stderr)

    def test_rejects_absurd_size(self) -> None:
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", self.out("x.png"),
                    "--width", "9000", "--height", "9000"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("E_BAD_ARGS", proc.stderr)

    def test_rejects_bad_crf(self) -> None:
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", self.out("x.png"),
                    "--width", "320", "--height", "240", "--crf", "99"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--crf", proc.stderr)


class TestStill(RendererTestCase):
    def test_png_dimensions_and_content(self) -> None:
        from PIL import Image, ImageStat
        path = self.out("clean.png")
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", path,
                    "--width", "1080", "--height", "1350"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with Image.open(path) as im:
            self.assertEqual(im.size, (2160, 2700))
            self.assertGreater(max(ImageStat.Stat(im.convert("RGB")).stddev), 2)

    def test_scale_one(self) -> None:
        from PIL import Image
        path = self.out("clean1x.png")
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", path,
                    "--width", "540", "--height", "675", "--scale", "1"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with Image.open(path) as im:
            self.assertEqual(im.size, (540, 675))

    def test_jpeg_output(self) -> None:
        from PIL import Image
        path = self.out("clean.jpg")
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", path,
                    "--width", "540", "--height", "675", "--scale", "1"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with Image.open(path) as im:
            self.assertEqual(im.format, "JPEG")

    def test_supersample_keeps_output_size(self) -> None:
        from PIL import Image
        path = self.out("clean_ss.png")
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", path,
                    "--width", "540", "--height", "675", "--scale", "1", "--supersample", "2"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with Image.open(path) as im:
            self.assertEqual(im.size, (540, 675))

    def test_transparent_png_has_alpha(self) -> None:
        from PIL import Image
        path = self.out("alpha.png")
        proc = run(["--html", str(FIXTURES / "transparent.html"), "--out", path,
                    "--width", "320", "--height", "240", "--scale", "1", "--transparent"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with Image.open(path) as im:
            self.assertEqual(im.mode, "RGBA")
            self.assertEqual(im.getpixel((2, 2))[3], 0)
            self.assertEqual(im.getpixel((160, 120))[3], 255)

    def test_time_seek_changes_frame(self) -> None:
        a, b = self.out("t0.png"), self.out("t1.png")
        for path, t in ((a, "0"), (b, "1.5")):
            proc = run(["--html", str(FIXTURES / "video.html"), "--out", path,
                        "--width", "320", "--height", "568", "--scale", "1", "--time", t])
            self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotEqual(Path(a).read_bytes(), Path(b).read_bytes())

    def test_deterministic_png(self) -> None:
        a, b = self.out("det_a.png"), self.out("det_b.png")
        for path in (a, b):
            proc = run(["--html", str(FIXTURES / "clean.html"), "--out", path,
                        "--width", "320", "--height", "400", "--scale", "1"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(Path(a).read_bytes(), Path(b).read_bytes())

    def test_metadata_json(self) -> None:
        meta = self.out("still.json")
        proc = run(["--html", str(FIXTURES / "clean.html"), "--out", self.out("m.png"),
                    "--width", "320", "--height", "400", "--scale", "1", "--metadata", meta])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(Path(meta).read_text(encoding="utf-8"))
        self.assertEqual(data["tool"], "code2vid")
        self.assertEqual(data["kind"], "still")
        self.assertEqual(data["output"]["width"], 320)
        self.assertIn("sha256", data["scene"])


class TestSecurity(RendererTestCase):
    def test_external_request_is_blocked_and_reported(self) -> None:
        proc = run(["--html", str(FIXTURES / "external.html"), "--out", self.out("ext.png"),
                    "--width", "320", "--height", "400", "--scale", "1"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("blocked external request", proc.stderr)

    def test_strict_turns_page_errors_fatal(self) -> None:
        proc = run(["--html", str(FIXTURES / "broken.html"), "--out", self.out("broken.png"),
                    "--width", "320", "--height", "400", "--scale", "1", "--strict"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("E_PAGE_ERROR", proc.stderr)

    def test_page_error_is_reported_without_strict(self) -> None:
        proc = run(["--html", str(FIXTURES / "broken.html"), "--out", self.out("broken2.png"),
                    "--width", "320", "--height", "400", "--scale", "1"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("WARN pageerror", proc.stderr)


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg not on PATH")
class TestVideo(RendererTestCase):
    def _video(self, name: str, *extra: str) -> subprocess.CompletedProcess:
        return run(["--html", str(FIXTURES / "video.html"), "--out", self.out(name),
                    "--width", "320", "--height", "568", "--fps", "10", "--duration", "1", *extra])

    def test_mp4_specs(self) -> None:
        proc = self._video("v.mp4")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("OK video", proc.stdout)
        self.assertIn("pix_fmt=yuv420p", proc.stdout)
        self.assertIn("frames=10", proc.stdout)

    def test_workers_parallel_same_frame_count(self) -> None:
        proc = self._video("vw.mp4", "--workers", "2")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("frames=10", proc.stdout)

    def test_contact_sheet_and_key_frames(self) -> None:
        sheet = self.out("sheet.jpg")
        keys = self.out("keys")
        proc = self._video("vk.mp4", "--contact-sheet", sheet, "--key-frames", keys)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(Path(sheet).is_file())
        self.assertEqual(len(list(Path(keys).glob("key_*.png"))), 3)

    def test_motion_blur_keeps_frame_count(self) -> None:
        proc = self._video("vb.mp4", "--motion-blur", "2")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("frames=10", proc.stdout)

    def test_supersample_video(self) -> None:
        proc = self._video("vs.mp4", "--supersample", "2")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("320x568", proc.stdout)

    def test_gif_output(self) -> None:
        proc = self._video("v.gif")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(Path(self.out("v.gif")).is_file())

    def test_webm_output(self) -> None:
        proc = self._video("v.webm")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(Path(self.out("v.webm")).is_file())

    def test_no_seek_is_structured_error(self) -> None:
        proc = run(["--html", str(FIXTURES / "no-seek.html"), "--out", self.out("ns.mp4"),
                    "--width", "320", "--height", "240", "--fps", "10", "--duration", "0.5"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("E_NO_SEEK", proc.stderr)

    def test_cache_reuses_frames(self) -> None:
        cache = self.out("cache")
        first = self._video("c1.mp4", "--cache-dir", cache)
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self._video("c2.mp4", "--cache-dir", cache)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("cache: reusing 10/10 frames", second.stdout)

    def test_audio_mux(self) -> None:
        wav = self.out("tone.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        "sine=frequency=220:duration=1", "-ar", "48000", "-ac", "2", wav],
                       check=True, capture_output=True)
        proc = self._video("va.mp4", "--audio", wav)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("audio=aac", proc.stdout)

    def test_metadata_records_video_facts(self) -> None:
        meta = self.out("v.json")
        proc = self._video("vm.mp4", "--metadata", meta)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(Path(meta).read_text(encoding="utf-8"))
        self.assertEqual(data["kind"], "video")
        self.assertEqual(data["result"]["frames"], 10)
        self.assertEqual(data["result"]["probe"]["video"]["codec"], "h264")


if __name__ == "__main__":
    unittest.main()
