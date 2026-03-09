import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_text_replacer import (
    load_config,
    find_non_overlapping_matches,
    replace_line,
    process_file,
)


class TestConfigAndReplaceIntegration(unittest.TestCase):

    def test_config_to_replace_line_pipeline(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as f:
            f.write("foo=bar\nbaz=qux\n")
            f.flush()
            path = f.name
        pairs = load_config(path)
        self.assertGreater(len(pairs), 0)
        out, count = replace_line("foobazfoo", pairs)
        self.assertEqual(out, "barquxbar")
        self.assertEqual(count, 9)

    def test_multiple_keys_from_config_non_overlapping(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as f:
            f.write("aa=X\nbb=Y\n")
            f.flush()
            path = f.name
        pairs = load_config(path)
        out, count = replace_line("aabbaa", pairs)
        self.assertEqual(out, "XYX")
        self.assertEqual(count, 6)


class TestProcessFileIntegration(unittest.TestCase):

    def test_process_file_reads_config_and_text_from_disk(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as cfg:
            cfg.write("a=z\n")
            cfg.flush()
            cfg_path = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("line1a\nline2aa\n")
            txt.flush()
            txt_path = txt.name
        out = process_file(cfg_path, txt_path)
        lines = out.splitlines()
        self.assertEqual(lines[0], "line2zz")
        self.assertEqual(lines[1], "line1z")

    def test_process_file_preserves_unchanged_lines_at_end(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as cfg:
            cfg.write("x=y\n")
            cfg.flush()
            cfg_path = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("aaa\n")
            txt.write("bbb\n")
            txt.write("ccc\n")
            txt.flush()
            txt_path = txt.name
        out = process_file(cfg_path, txt_path)
        self.assertEqual(out.splitlines(), ["aaa", "bbb", "ccc"])

    def test_process_file_empty_line_in_text(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as cfg:
            cfg.write("a=z\n")
            cfg.flush()
            cfg_path = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("a\n\nb\n")
            txt.flush()
            txt_path = txt.name
        out = process_file(cfg_path, txt_path)
        lines = out.splitlines()
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[1], "")

    def test_process_file_small_and_big_sample(self):
        root = Path(__file__).resolve().parent.parent
        for name, cfg_name, txt_name, expected_lines in [
            ("normal", "sample_config.txt", "sample_text.txt", 4),
            ("big", "sample_config_big.txt", "sample_text_big.txt", 400),
        ]:
            cfg = root / cfg_name
            txt = root / txt_name
            if not cfg.exists() or not txt.exists():
                continue
            with self.subTest(sample=name):
                out = process_file(str(cfg), str(txt))
                lines = out.splitlines()
                self.assertEqual(len(lines), expected_lines, f"sample={name}")
                self.assertGreater(len(out), 0, f"sample={name}")


class TestFindMatchesAndReplaceIntegration(unittest.TestCase):

    def test_matches_applied_in_correct_order(self):
        pairs = [("bb", "y"), ("a", "z")]
        matches = find_non_overlapping_matches("bbabb", pairs)
        self.assertEqual(len(matches), 3)
        out, count = replace_line("bbabb", pairs)
        self.assertEqual(out, "yzy")
        self.assertEqual(count, 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
