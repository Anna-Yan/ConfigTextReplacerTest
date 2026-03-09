import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def run_cli(config_path: str, text_path: str):
    script = project_root() / "config_text_replacer.py"
    result = subprocess.run(
        [sys.executable, str(script), config_path, text_path],
        capture_output=True,
        text=True,
        timeout=10,
        cwd=str(project_root()),
    )
    return result.returncode, result.stdout, result.stderr


class TestE2ESuccess(unittest.TestCase):

    def test_e2e_sample_files(self):
        cfg = str(project_root() / "sample_config.txt")
        txt = str(project_root() / "sample_text.txt")
        code, out, err = run_cli(cfg, txt)
        self.assertEqual(code, 0, msg=f"stderr: {err}")
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 4)
        self.assertEqual(lines[0], "b#sjcf_znsyybvo!")
        self.assertEqual(lines[3], "cnhjrfyjvth3nxr")

    def test_e2e_big_sample_files(self):
        cfg = str(project_root() / "sample_config_big.txt")
        txt = str(project_root() / "sample_text_big.txt")
        if not Path(cfg).exists() or not Path(txt).exists():
            self.skipTest("Big sample files not found")
        code, out, err = run_cli(cfg, txt)
        self.assertEqual(code, 0, msg=f"stderr: {err}")
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 400)
        self.assertIn("xyz pqw run", out)

    def test_e2e_temp_files(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=z\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("aaa\n")
            t.flush()
            txt = t.name
        code, out, err = run_cli(cfg, txt)
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "zzz")

    def test_e2e_unchanged_output(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("x=y\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("hello\n")
            t.flush()
            txt = t.name
        code, out, err = run_cli(cfg, txt)
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "hello")


class TestE2EErrorHandling(unittest.TestCase):

    def test_e2e_wrong_arg_count(self):
        script = project_root() / "config_text_replacer.py"
        for args in [[], [str(project_root() / "sample_config.txt")]]:
            result = subprocess.run(
                [sys.executable, str(script)] + args,
                capture_output=True,
                text=True,
                timeout=5,
                cwd=str(project_root()),
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("Usage", result.stderr)

    def test_e2e_config_not_found(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            t.write("x\n")
            t.flush()
            txt = t.name
        code, out, err = run_cli("/nonexistent/config.cfg", txt)
        self.assertEqual(code, 1)
        self.assertIn("not found", err)

    def test_e2e_text_not_found(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=b\n")
            c.flush()
            cfg = c.name
        code, out, err = run_cli(cfg, "/nonexistent/text.txt")
        self.assertEqual(code, 1)
        self.assertIn("not found", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
