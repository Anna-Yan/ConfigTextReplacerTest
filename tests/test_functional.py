import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_text_replacer import process_file, load_config, replace_line


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


class TestFunctionalRequirements(unittest.TestCase):

    def test_REQ_config_key_value_pairs(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as f:
            f.write("key1=val1\nkey2=val2\n")
            f.flush()
            pairs = load_config(f.name)
        self.assertEqual(pairs, [("key1", "val1"), ("key2", "val2")])

    def test_REQ_replace_key_by_value(self):
        out, _ = replace_line("hello", [("he", "X"), ("l", "L")])
        self.assertEqual(out, "XLLo")

    def test_REQ_non_overlapping_matches_only(self):
        out, _ = replace_line("aaaa", [("aa", "x")])
        self.assertEqual(out, "xx")

    def test_REQ_sort_by_symbols_replaced_desc(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=z\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("a\n")
            t.write("aaaa\n")
            t.write("aa\n")
            t.flush()
            txt = t.name
        out = process_file(cfg, txt)
        lines = out.splitlines()
        self.assertEqual(lines[0], "zzzz")
        self.assertEqual(lines[1], "zz")
        self.assertEqual(lines[2], "z")

    def test_REQ_unchanged_lines_after_changed(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=z\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("xyz\n")
            t.write("a\n")
            t.flush()
            txt = t.name
        out = process_file(cfg, txt)
        self.assertEqual(out.splitlines(), ["z", "xyz"])

    def test_REQ_output_to_console_content(self):
        cases = [
            ("normal", "sample_config.txt", "sample_text.txt", 4, ["jgreyk6hnze", "cnhjrfyjvth3nxr"]),
            ("big", "sample_config_big.txt", "sample_text_big.txt", 400, ["xyz pqw run", "THE AND FOR"]),
        ]
        for name, cfg_name, txt_name, expected_len, must_contain in cases:
            cfg = project_root() / cfg_name
            txt = project_root() / txt_name
            if not cfg.exists() or not txt.exists():
                continue
            with self.subTest(sample=name):
                out = process_file(str(cfg), str(txt))
                self.assertEqual(len(out.splitlines()), expected_len, f"sample={name}")
                for s in must_contain:
                    self.assertIn(s, out, f"sample={name}")


class TestFunctionalUserScenarios(unittest.TestCase):

    def test_scenario_user_provides_sample_files(self):
        for name, config_file, text_file, expected_lines, check_in_output in [
            ("small", "sample_config.txt", "sample_text.txt", 4, "b#sjcf_"),
            ("big", "sample_config_big.txt", "sample_text_big.txt", 400, "xyz pqw run"),
        ]:
            cfg = project_root() / config_file
            txt = project_root() / text_file
            if not cfg.exists() or not txt.exists():
                continue
            with self.subTest(sample=name):
                out = process_file(str(cfg), str(txt))
                lines = out.splitlines()
                self.assertEqual(len(lines), expected_lines, f"sample={name}")
                self.assertIn(check_in_output, out, f"sample={name}")

    def test_scenario_single_replacement_per_line(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("old=new\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("old\n")
            t.write("old\n")
            t.flush()
            txt = t.name
        out = process_file(cfg, txt)
        self.assertEqual(out.strip(), "new\nnew")

    def test_scenario_no_matches_in_text(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("x=y\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("a\nb\nc\n")
            t.flush()
            txt = t.name
        out = process_file(cfg, txt)
        self.assertEqual(out.splitlines(), ["a", "b", "c"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
