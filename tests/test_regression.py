import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_text_replacer import process_file, load_config, replace_line


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


class TestRegressionFixedScenarios(unittest.TestCase):

    def test_sample_config_and_text_golden_output(self):
        out = process_file(
            str(project_root() / "sample_config.txt"),
            str(project_root() / "sample_text.txt"),
        )
        expected = (
            "b#sjcf_znsyybvo!\n"
            "dzjf#zemfzocfnz%\n"
            "jgreyk6hnze\n"
            "cnhjrfyjvth3nxr"
        )
        self.assertEqual(out, expected)

    def test_single_key_single_line_regression(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("x=Y\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("xxx\n")
            t.flush()
            txt = t.name
        out = process_file(cfg, txt)
        self.assertEqual(out.strip(), "YYY")

    def test_non_overlapping_bb_regression(self):
        out, count = replace_line("bbbb", [("bb", "y")])
        self.assertEqual(out, "yy")
        self.assertEqual(count, 4)

    def test_sort_order_regression(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=z\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("a\n")
            t.write("aaa\n")
            t.write("aa\n")
            t.write("x\n")
            t.flush()
            txt = t.name
        out = process_file(cfg, txt)
        lines = out.splitlines()
        self.assertEqual(lines[0], "zzz")
        self.assertEqual(lines[1], "zz")
        self.assertEqual(lines[2], "z")
        self.assertEqual(lines[3], "x")

    def test_config_parsing_regression(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as f:
            f.write("  a = b  \n\nc=d\n")
            f.flush()
            pairs = load_config(f.name)
        self.assertEqual(pairs, [("a", "b"), ("c", "d")])

    def test_case_sensitivity_regression(self):
        out, _ = replace_line("aAaa", [("a", "z"), ("A", "Z")])
        self.assertEqual(out, "zZzz")

    def test_big_sample_regression(self):
        config_path = project_root() / "sample_config_big.txt"
        text_path = project_root() / "sample_text_big.txt"
        self.assertTrue(config_path.exists(), "sample_config_big.txt missing")
        self.assertTrue(text_path.exists(), "sample_text_big.txt missing")
        out = process_file(str(config_path), str(text_path))
        lines = out.splitlines()
        self.assertEqual(len(lines), 400, "Output must have same number of lines as input")
        self.assertIn("xyz pqw run", out, "Unchanged line must appear in output")
        self.assertTrue(
            any("1" in ln or "THE" in ln or "2" in ln for ln in lines[:50]),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
