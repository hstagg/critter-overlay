"""Tests for the film tools' pure parts: word alignment (vo.py) and caption
grouping (edit.py). No models, ffmpeg or takes needed; numpy and Pillow are."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1] / "desk"))

import edit  # noqa: E402
import vo  # noqa: E402


def words(*lines):
    return [(w, n) for n, ln in enumerate(lines) for w in ln.split()]


class Align(unittest.TestCase):
    def test_keeps_script_words_when_whisper_mishears(self):
        heard = [("The", 0.0, 0.1), ("spreadsheet", 0.1, 0.5), ("has", 0.5, 0.7), ("one,", 0.7, 1.0)]
        out = vo.align(words("The spreadsheet has won."), heard)
        self.assertEqual([w["w"] for w in out], ["The", "spreadsheet", "has", "won."])
        self.assertEqual((out[3]["t0"], out[3]["t1"]), (0.7, 1.0))   # shared out between neighbours

    def test_numbers_heard_as_digits_get_ordered_times(self):
        heard = [("It's", 0.0, 0.2), ("340", 0.2, 0.6), ("and", 0.6, 0.8)]
        out = vo.align(words("It's three forty and"), heard)
        times = [(w["t0"], w["t1"]) for w in out]
        self.assertEqual(times[0], (0.0, 0.2))
        self.assertEqual(times[3], (0.6, 0.8))
        self.assertTrue(0.2 <= times[1][0] < times[2][0] < 0.6)

    def test_lines_are_kept(self):
        heard = [("a", 0, 0.1), ("b", 0.1, 0.2), ("c", 0.5, 0.6)]
        out = vo.align(words("a b", "c"), heard)
        self.assertEqual([w["line"] for w in out], [0, 0, 1])


class Captions(unittest.TestCase):
    def w(self, text, t0, line):
        return {"w": text, "t0": t0, "t1": t0 + 0.2, "line": line}

    def test_groups_break_at_lines_punctuation_and_size(self):
        ws = [self.w("one", 0.0, 0), self.w("two", 0.2, 0), self.w("three", 0.4, 0), self.w("four", 0.6, 0),
              self.w("five.", 0.8, 0), self.w("six", 1.0, 0), self.w("seven", 1.4, 1)]
        groups = [[w for w, _ in g] for _, _, g in edit.caption_chunks(ws, 3, 0.0)]
        self.assertEqual(groups, [["one", "two", "three"], ["four", "five"], ["six"], ["seven"]])

    def test_times_offset_and_never_overlap(self):
        ws = [self.w("a", 0.0, 0), self.w("b.", 0.2, 0), self.w("c", 3.0, 1)]
        ch = edit.caption_chunks(ws, 3, 0.5)
        self.assertEqual(ch[0][0], 0.5)
        self.assertLessEqual(ch[0][1], ch[1][0])
        self.assertAlmostEqual(ch[0][1], 0.5 + 0.4 + 0.35)       # leaves 0.35 s after a pause


class Cuts(unittest.TestCase):
    def test_every_cut_is_json_once_its_vars_are_filled(self):
        import json
        import re
        for f in sorted((Path(__file__).parent / "cuts").glob("*.json")):
            with self.subTest(cut=f.name):
                json.loads(re.sub(r"\{(\w+)\}", "1", f.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
