import sys
import tempfile
import unittest
from pathlib import Path


from config_text_replacer import process_file, load_config, replace_line

class TestRegressionFixedScenarios(unittest.TestCase):

    def test_sample_config_and_text_golden_output(self):
        config_path = DATA / "sample_config.txt"
        text_path = DATA / "sample_text.txt"
        self.assertTrue(config_path.exists(), f"{config_path} missing")
        self.assertTrue(text_path.exists(), f"{text_path} missing")
        out = process_file(str(config_path), str(text_path))
        expected = (
            "b#sjcf_znsyybvo!\n"
            "dzjf#zemfzocfnz%\n"
            "jgreyk6hnze\n"
            "cnhjrfyjvth3nxr"
        )
        self.assertEqual(out, expected)

    def test_single_key_single_line_regression(self):
        with temp_config("x=Y\n") as cfg, temp_text("xxx\n") as txt:
            out = process_file(cfg.name, txt.name)
        self.assertEqual(out.strip(), "YYY")

    def test_non_overlapping_bb_regression(self):
        out, count = replace_line("bbbb", [("bb", "y")])
        self.assertEqual(out, "yy")
        self.assertEqual(count, 4)

    def test_sort_order_regression(self):
        with temp_config("a=z\n") as cfg, temp_text("a\naaa\naa\nx\n") as txt:
            out = process_file(cfg.name, txt.name)
        lines = out.splitlines()
        self.assertEqual(lines[0], "zzz")
        self.assertEqual(lines[1], "zz")
        self.assertEqual(lines[2], "z")
        self.assertEqual(lines[3], "x")

    def test_config_parsing_regression(self):
        with temp_config("  a = b  \n\nc=d\n") as cfg:
            pairs = load_config(cfg.name)
        self.assertEqual(pairs, [("a", "b"), ("c", "d")])

    def test_case_sensitivity_regression(self):
        out, _ = replace_line("aAaa", [("a", "z"), ("A", "Z")])
        self.assertEqual(out, "zZzz")

    def test_big_sample_regression(self):
        config_path = DATA / "sample_config_big.txt"
        text_path = DATA / "sample_text_big.txt"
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
