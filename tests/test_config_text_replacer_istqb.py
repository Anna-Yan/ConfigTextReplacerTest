import io
import runpy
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
    main,
)


class TestLoadConfigEquivalencePartitioning(unittest.TestCase):

    def test_valid_config_single_pair(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("a=b\n")
            f.flush()
            self.assertEqual(load_config(f.name), [("a", "b")])

    def test_valid_config_multiple_pairs(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("a=z\nbb=y\nC=X\n")
            f.flush()
            self.assertEqual(load_config(f.name), [("a", "z"), ("bb", "y"), ("C", "X")])

    def test_config_with_whitespace(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("  key  =  value  \n")
            f.flush()
            self.assertEqual(load_config(f.name), [("key", "value")])

    def test_config_skips_empty_lines_and_no_equals(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("\n\nfoo=bar\n\nnoequals\n\n")
            f.flush()
            self.assertEqual(load_config(f.name), [("foo", "bar")])

    def test_config_file_not_found(self):
        with self.assertRaises(FileNotFoundError) as ctx:
            load_config("/nonexistent/path/config.txt")
        self.assertIn("not found", str(ctx.exception))

    def test_empty_config_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("")
            f.flush()
            self.assertEqual(load_config(f.name), [])


class TestReplaceLineBoundaryValue(unittest.TestCase):

    def test_empty_line(self):
        self.assertEqual(replace_line("", [("a", "z")]), ("", 0))

    def test_line_no_matches(self):
        self.assertEqual(replace_line("xyz", [("a", "z")]), ("xyz", 0))

    def test_line_single_match_single_char(self):
        self.assertEqual(replace_line("a", [("a", "z")]), ("z", 1))

    def test_line_single_match_multi_char_key(self):
        self.assertEqual(replace_line("bb", [("bb", "y")]), ("y", 2))

    def test_line_multiple_non_overlapping_same_key(self):
        self.assertEqual(replace_line("aaaa", [("a", "z")]), ("zzzz", 4))

    def test_line_longer_key_takes_precedence(self):
        self.assertEqual(replace_line("bbb", [("b", "x"), ("bb", "y")]), ("yx", 3))

    def test_line_boundary_single_char_line_matched(self):
        self.assertEqual(replace_line("a", [("a", "A")]), ("A", 1))


class TestFindNonOverlappingMatchesDecisionTable(unittest.TestCase):

    def test_non_overlapping_bb_twice(self):
        pairs = [("bb", "y")]
        self.assertEqual(find_non_overlapping_matches("bbbb", pairs), [
            (0, 2, "bb", "y"),
            (2, 4, "bb", "y"),
        ])

    def test_case_sensitive_C_not_lowercase(self):
        pairs = [("C", "X"), ("a", "z")]
        self.assertEqual(find_non_overlapping_matches("abc", pairs), [(0, 1, "a", "z")])

    def test_case_sensitive_C_matched(self):
        pairs = [("C", "X")]
        self.assertEqual(find_non_overlapping_matches("CaC", pairs), [
            (0, 1, "C", "X"),
            (2, 3, "C", "X"),
        ])

    def test_longest_key_first_bb_vs_b(self):
        pairs = [("b", "1"), ("bb", "2")]
        matches = find_non_overlapping_matches("bbb", pairs)
        self.assertEqual(matches, [(0, 2, "bb", "2"), (2, 3, "b", "1")])


class TestReplaceLineWhiteBox(unittest.TestCase):

    def test_branch_no_matches_returns_unchanged(self):
        out, count = replace_line("hello", [("x", "y")])
        self.assertEqual(out, "hello")
        self.assertEqual(count, 0)

    def test_branch_with_matches_returns_new_line_and_count(self):
        out, count = replace_line("aba", [("a", "z")])
        self.assertEqual(out, "zbz")
        self.assertEqual(count, 2)

    def test_branch_multiple_keys(self):
        out, count = replace_line("jgrebbk6hnae", [("a", "z"), ("bb", "y")])
        self.assertEqual(out, "jgreyk6hnze")
        self.assertEqual(count, 3)


class TestProcessFileWhiteBox(unittest.TestCase):

    def test_text_file_not_found(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("a=b\n")
            cfg.flush()
            cfg_name = cfg.name
        with self.assertRaises(FileNotFoundError) as ctx:
            process_file(cfg_name, "/nonexistent/text.txt")
        self.assertIn("Text file not found", str(ctx.exception))

    def test_empty_config_raises(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("hello\n")
            txt.flush()
            txt_name = txt.name
        with self.assertRaises(ValueError) as ctx:
            process_file(cfg_name, txt_name)
        self.assertIn("no valid", str(ctx.exception))

    def test_changed_lines_sorted_desc_by_count(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("a=z\n")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("a\n")
            txt.write("no\n")
            txt.write("aaa\n")
            txt.flush()
            txt_name = txt.name
        out = process_file(cfg_name, txt_name)
        lines = out.splitlines()
        self.assertEqual(lines[0], "zzz")
        self.assertEqual(lines[1], "z")
        self.assertEqual(lines[2], "no")

    def test_all_lines_unchanged(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("x=y\n")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("a\nb\n")
            txt.flush()
            txt_name = txt.name
        out = process_file(cfg_name, txt_name)
        self.assertEqual(out.splitlines(), ["a", "b"])


class TestFunctionalRequirements(unittest.TestCase):

    def test_sample_requirement_output(self):
        base = Path(__file__).resolve().parent.parent
        config_path = str(base / "sample_config.txt")
        text_path = str(base / "sample_text.txt")
        out = process_file(config_path, text_path)
        lines = out.splitlines()
        self.assertEqual(lines[0], "b#sjcf_znsyybvo!")
        self.assertEqual(lines[1], "dzjf#zemfzocfnz%")
        self.assertEqual(lines[2], "jgreyk6hnze")
        self.assertEqual(lines[3], "cnhjrfyjvth3nxr")

    def test_non_overlapping_no_double_replace(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("aa=x\n")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("aaaa\n")
            txt.flush()
            txt_name = txt.name
        out = process_file(cfg_name, txt_name)
        self.assertEqual(out.strip(), "xx")

    def test_special_chars_in_key_escaped(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("a.b=x\n")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("a.b\n")
            txt.flush()
            txt_name = txt.name
        out = process_file(cfg_name, txt_name)
        self.assertEqual(out.strip(), "x")


class TestNegativeAndErrorHandling(unittest.TestCase):

    def test_config_key_empty_skipped(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("=value\n")
            f.flush()
            self.assertEqual(load_config(f.name), [])

    def test_main_usage_wrong_args(self):
        old = sys.argv
        try:
            sys.argv = ["prog"]
            self.assertEqual(main(), 2)
            sys.argv = ["prog", "a"]
            self.assertEqual(main(), 2)
        finally:
            sys.argv = old

    def test_main_file_not_found_returns_1(self):
        old_argv, old_stderr = sys.argv, sys.stderr
        try:
            sys.argv = ["prog", "/nonexistent.cfg", "/nonexistent.txt"]
            sys.stderr = io.StringIO()
            self.assertEqual(main(), 1)
        finally:
            sys.argv, sys.stderr = old_argv, old_stderr

    def test_main_empty_config_returns_1(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("x\n")
            t.flush()
            txt = t.name
        old_argv, old_stderr = sys.argv, sys.stderr
        try:
            sys.argv = ["prog", cfg, txt]
            sys.stderr = io.StringIO()
            self.assertEqual(main(), 1)
        finally:
            sys.argv, sys.stderr = old_argv, old_stderr

    def test_main_success_returns_0_and_prints_output(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=z\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("a\n")
            t.flush()
            txt = t.name
        old_argv, old_stdout = sys.argv, sys.stdout
        try:
            sys.argv = ["prog", cfg, txt]
            buf = io.StringIO()
            sys.stdout = buf
            self.assertEqual(main(), 0)
            self.assertEqual(buf.getvalue().strip(), "z")
        finally:
            sys.argv, sys.stdout = old_argv, old_stdout

    def test_main_entry_point_exits_with_code(self):
        script_path = Path(__file__).resolve().parent.parent / "config_text_replacer.py"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=z\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("a\n")
            t.flush()
            txt = t.name
        old_argv = sys.argv
        try:
            sys.argv = [str(script_path), cfg, txt]
            with self.assertRaises(SystemExit) as ctx:
                runpy.run_path(str(script_path), run_name="__main__")
            self.assertEqual(ctx.exception.code, 0)
        finally:
            sys.argv = old_argv


class TestExtraTestCases(unittest.TestCase):

    def test_value_with_equals_sign(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("k=v=w\n")
            f.flush()
            self.assertEqual(load_config(f.name), [("k", "v=w")])

    def test_empty_value_allowed(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("key=\n")
            f.flush()
            self.assertEqual(load_config(f.name), [("key", "")])

    def test_replace_with_empty_value(self):
        out, count = replace_line("aa", [("a", "")])
        self.assertEqual(out, "")
        self.assertEqual(count, 2)

    def test_unicode_in_config_and_text(self):
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".txt", delete=False) as cfg:
            cfg.write("é=É\n")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".txt", delete=False) as txt:
            txt.write("café\n")
            txt.flush()
            txt_name = txt.name
        out = process_file(cfg_name, txt_name)
        self.assertIn("cafÉ", out)

    def test_single_line_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("a=z\n")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("a")
            txt.flush()
            txt_name = txt.name
        out = process_file(cfg_name, txt_name)
        self.assertEqual(out, "z")

    def test_tie_in_replace_count_preserves_order(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as cfg:
            cfg.write("a=z\n")
            cfg.flush()
            cfg_name = cfg.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as txt:
            txt.write("aa\n")
            txt.write("aa\n")
            txt.flush()
            txt_name = txt.name
        out = process_file(cfg_name, txt_name)
        lines = out.splitlines()
        self.assertEqual(lines[0], "zz")
        self.assertEqual(lines[1], "zz")


if __name__ == "__main__":
    unittest.main(verbosity=2)
