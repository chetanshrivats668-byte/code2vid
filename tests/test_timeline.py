"""Tests for the timeline engine, subtitles, media analysis and timeline renderer.

Run with:  python -m unittest discover -s tests -v
Unit tests need only Python; integration tests need ffmpeg/ffprobe (skipped otherwise).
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
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import timeline as tlmod  # noqa: E402
import subtitles as submod  # noqa: E402

HAS_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
RENDER_TIMELINE = SCRIPTS / "render_timeline.py"
MEDIA_ANALYZE = SCRIPTS / "media_analyze.py"


def run_script(script: Path, args: list[str], timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), *args],
                          capture_output=True, text=True, timeout=timeout)


class TestFrameMath(unittest.TestCase):
    def test_frame_time_roundtrip(self) -> None:
        self.assertAlmostEqual(tlmod.frame_to_time(30, 30), 1.0)
        self.assertEqual(tlmod.time_to_frame(1.0, 30), 30)
        self.assertAlmostEqual(tlmod.snap_to_frame(1.01, 30), 1.0)

    def test_timecode(self) -> None:
        self.assertEqual(tlmod.timecode(0, 30), "00:00:00:00")
        self.assertEqual(tlmod.timecode(61.5, 30), "00:01:01:15")
        self.assertEqual(tlmod.timecode(3661, 30), "01:01:01:00")
        self.assertEqual(tlmod.timecode(-5, 30), "00:00:00:00")


class TestClipOperations(unittest.TestCase):
    def clip(self) -> dict:
        return {"id": "c1", "source": "a.mp4", "start": 2.0, "duration": 4.0, "in": 1.0}

    def test_clip_end_and_source_out(self) -> None:
        c = self.clip()
        self.assertEqual(tlmod.clip_end(c), 6.0)
        self.assertEqual(tlmod.clip_source_out(c), 5.0)

    def test_trim(self) -> None:
        c = tlmod.trim_clip(self.clip(), new_start=1.0, new_duration=2.0, new_in=0.5)
        self.assertEqual((c["start"], c["duration"], c["in"]), (1.0, 2.0, 0.5))
        with self.assertRaises(tlmod.TimelineError):
            tlmod.trim_clip(self.clip(), new_duration=0)

    def test_split(self) -> None:
        left, right = tlmod.split_clip(self.clip(), 4.0)
        self.assertEqual(left["duration"], 2.0)
        self.assertEqual(right["start"], 4.0)
        self.assertEqual(right["duration"], 2.0)
        self.assertEqual(right["in"], 3.0)          # 1.0 + 2.0 * speed 1
        self.assertEqual(right["id"], "c1b")
        with self.assertRaises(tlmod.TimelineError):
            tlmod.split_clip(self.clip(), 10.0)

    def test_split_with_speed(self) -> None:
        c = self.clip()
        c["speed"] = 2.0
        left, right = tlmod.split_clip(c, 4.0)
        self.assertEqual(right["in"], 5.0)          # 1.0 + 2.0 * 2.0

    def test_speed_keeps_source_span(self) -> None:
        c = tlmod.set_speed(self.clip(), 2.0)
        self.assertEqual(c["duration"], 2.0)
        self.assertEqual(tlmod.clip_source_out(c), 5.0)
        with self.assertRaises(tlmod.TimelineError):
            tlmod.set_speed(self.clip(), 50)

    def test_duplicate_and_move(self) -> None:
        dup = tlmod.duplicate_clip(self.clip())
        self.assertEqual(dup["start"], 6.0)
        moved = tlmod.move_clip(self.clip(), 0.0)
        self.assertEqual(moved["start"], 0.0)
        with self.assertRaises(tlmod.TimelineError):
            tlmod.move_clip(self.clip(), -1)


class TestValidation(unittest.TestCase):
    def base(self) -> dict:
        return {
            "version": 1, "name": "t", "width": 640, "height": 360, "fps": 30,
            "tracks": [{"id": "v1", "type": "video", "clips": [
                {"id": "c1", "source": "a.mp4", "start": 0, "duration": 2},
                {"id": "c2", "source": "b.mp4", "start": 2, "duration": 2},
            ]}],
        }

    def codes(self, tl: dict) -> set[str]:
        return {i["code"] for i in tlmod.validate_timeline(tl, check_files=False)}

    def test_valid_timeline(self) -> None:
        self.assertEqual(self.codes(self.base()), set())

    def test_overlap_is_error(self) -> None:
        tl = self.base()
        tl["tracks"][0]["clips"][1]["start"] = 1.5
        self.assertIn("E_OVERLAP", self.codes(tl))

    def test_missing_source_is_error(self) -> None:
        tl = self.base()
        tl["tracks"][0]["clips"][0].pop("source")
        self.assertIn("E_SOURCE", self.codes(tl))

    def test_transition_longer_than_clip(self) -> None:
        tl = self.base()
        tl["tracks"][0]["clips"][1]["transition_in"] = {"type": "crossfade", "duration": 5}
        self.assertIn("E_TRANSITION_DUR", self.codes(tl))

    def test_unknown_transition_type(self) -> None:
        tl = self.base()
        tl["tracks"][0]["clips"][1]["transition_in"] = {"type": "sparkle", "duration": 0.5}
        self.assertIn("E_TRANSITION_TYPE", self.codes(tl))

    def test_bad_speed_and_fit(self) -> None:
        tl = self.base()
        tl["tracks"][0]["clips"][0]["speed"] = 99
        tl["tracks"][0]["clips"][0]["fit"] = "zoom"
        codes = self.codes(tl)
        self.assertIn("E_SPEED", codes)
        self.assertIn("E_FIT", codes)

    def test_text_clip_needs_content(self) -> None:
        tl = self.base()
        tl["tracks"].append({"id": "t1", "type": "text", "clips": [
            {"id": "x", "start": 0, "duration": 1, "text": {"content": "  "}}]})
        self.assertIn("E_TEXT", self.codes(tl))

    def test_timeline_duration(self) -> None:
        tl = self.base()
        self.assertEqual(tlmod.timeline_duration(tl), 4.0)
        tl["duration"] = 10.0
        self.assertEqual(tlmod.timeline_duration(tl), 10.0)


class TestSubtitles(unittest.TestCase):
    SRT = ("1\n00:00:01,000 --> 00:00:03,000\nHello world.\n\n"
           "2\n00:00:04,000 --> 00:00:06,000\nSecond line.\n")

    def test_parse_srt(self) -> None:
        cues = submod.parse_srt(self.SRT)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0]["start"], 1.0)
        self.assertEqual(cues[0]["end"], 3.0)
        self.assertEqual(cues[0]["text"], "Hello world.")

    def test_parse_vtt(self) -> None:
        vtt = "WEBVTT\n\n00:01.000 --> 00:03.000\nHello world.\n"
        cues = submod.parse_vtt(vtt)
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0]["start"], 1.0)

    def test_format_roundtrip(self) -> None:
        cues = submod.parse_srt(self.SRT)
        again = submod.parse_srt(submod.format_srt(cues))
        self.assertEqual(cues, again)

    def test_validate_clean(self) -> None:
        issues = submod.validate_cues(submod.parse_srt(self.SRT))
        self.assertEqual([i for i in issues if i["level"] == "error"], [])

    def test_validate_reading_speed(self) -> None:
        cues = [{"start": 0.0, "end": 0.8, "text": "This caption is far too fast to read comfortably."}]
        codes = {i["code"] for i in submod.validate_cues(cues)}
        self.assertIn("W_READING_SPEED", codes)

    def test_validate_time_order(self) -> None:
        cues = [{"start": 2.0, "end": 1.0, "text": "x"}]
        codes = {i["code"] for i in submod.validate_cues(cues)}
        self.assertIn("E_TIME_ORDER", codes)

    def test_shift_and_rescale(self) -> None:
        cues = submod.parse_srt(self.SRT)
        shifted = submod.shift_cues(cues, 0.5)
        self.assertEqual(shifted[0]["start"], 1.5)
        rescaled = submod.rescale_cues(cues, 2.0)
        self.assertEqual(rescaled[0]["end"], 6.0)

    def test_ass_conversion(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="c2v_subs_"))
        try:
            ass = submod.write_ass(submod.parse_srt(self.SRT), tmp / "s.ass",
                                   {"size": 40, "outline": 2}, 1920, 1080)
            text = ass.read_text(encoding="utf-8")
            self.assertIn("[Events]", text)
            self.assertIn("Dialogue: 0,0:00:01.00,0:00:03.00", text)
            self.assertIn("PlayResX: 1920", text)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not installed")
class TestTimelineIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix="c2v_tl_"))
        cls.clip_a = cls.tmp / "a.mp4"
        cls.clip_b = cls.tmp / "b.mp4"
        cls.music = cls.tmp / "music.wav"
        for out, src in ((cls.clip_a, "testsrc2"), (cls.clip_b, "smptebars")):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                            f"{src}=size=320x180:rate=30", "-t", "2",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)],
                           check=True, capture_output=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        "sine=frequency=330", "-t", "4", "-c:a", "pcm_s16le", str(cls.music)],
                       check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def project(self, name: str = "project.json") -> Path:
        tl = {
            "version": 1, "name": "test", "width": 320, "height": 180, "fps": 30,
            "tracks": [
                {"id": "v1", "type": "video", "clips": [
                    {"id": "c1", "source": "a.mp4", "start": 0, "duration": 1.5, "in": 0},
                    {"id": "c2", "source": "b.mp4", "start": 1.5, "duration": 1.5, "in": 0,
                     "transition_in": {"type": "crossfade", "duration": 0.4}},
                ]},
                {"id": "t1", "type": "text", "clips": [
                    {"id": "title", "start": 0.2, "duration": 1.0,
                     "text": {"content": "TEST", "size": 28, "color": "#ffffff"}},
                ]},
                {"id": "a1", "type": "audio", "clips": [
                    {"id": "m1", "source": "music.wav", "start": 0, "duration": 3.0, "in": 0,
                     "audio": {"gain_db": -6, "fade_in": 0.1, "fade_out": 0.2}},
                ]},
            ],
        }
        path = self.tmp / name
        path.write_text(json.dumps(tl), encoding="utf-8")
        return path

    def test_validate_cli_ok(self) -> None:
        proc = run_script(SCRIPTS / "timeline.py", ["validate", str(self.project())])
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_render_smoke(self) -> None:
        out = self.tmp / "out.mp4"
        meta = self.tmp / "out.json"
        proc = run_script(RENDER_TIMELINE, [
            "--timeline", str(self.project()), "--out", str(out),
            "--metadata", str(meta), "--quiet"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(out.is_file())
        report = json.loads(meta.read_text(encoding="utf-8"))
        self.assertTrue(report["verification"]["ok"], report["verification"])
        self.assertEqual(report["verification"]["video"]["width"], 320)
        self.assertAlmostEqual(report["verification"]["duration"], 3.0, delta=0.25)
        self.assertIsNotNone(report["verification"]["audio"])

    def test_missing_source_fails(self) -> None:
        tl = json.loads(self.project().read_text(encoding="utf-8"))
        tl["tracks"][0]["clips"][0]["source"] = "nope.mp4"
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps(tl), encoding="utf-8")
        proc = run_script(RENDER_TIMELINE, ["--timeline", str(bad),
                                            "--out", str(self.tmp / "bad.mp4")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("E_MISSING_SOURCE", proc.stderr)

    def test_invalid_json_is_usage_error(self) -> None:
        bad = self.tmp / "broken.json"
        bad.write_text("{not json", encoding="utf-8")
        proc = run_script(RENDER_TIMELINE, ["--timeline", str(bad),
                                            "--out", str(self.tmp / "x.mp4")])
        self.assertEqual(proc.returncode, 2)

    def test_deterministic_frames(self) -> None:
        from PIL import Image
        out1, out2 = self.tmp / "d1.mp4", self.tmp / "d2.mp4"
        for out in (out1, out2):
            proc = run_script(RENDER_TIMELINE, ["--timeline", str(self.project()),
                                                "--out", str(out), "--quiet"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
        frames = []
        for out in (out1, out2):
            png = out.with_suffix(".png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.0", "-i", str(out),
                            "-frames:v", "1", str(png)], check=True, capture_output=True)
            frames.append(Image.open(png).convert("RGB").tobytes())
        self.assertEqual(frames[0], frames[1])

    def test_media_analyze_smoke(self) -> None:
        out = self.tmp / "analysis.json"
        proc = run_script(MEDIA_ANALYZE, ["--input", str(self.clip_a), "--out", str(out),
                                          "--samples", "2"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(report["facts"]["video"]["width"], 320)
        self.assertIn("frame_stats", report["analysis"])
        self.assertIn("frame_diff", report["analysis"])


if __name__ == "__main__":
    unittest.main()


