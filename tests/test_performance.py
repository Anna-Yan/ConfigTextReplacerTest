import sys
import tempfile
import unittest
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_text_replacer import process_file


MAX_TIME_SMALL = 0.5
MAX_TIME_MEDIUM = 2.0
MAX_TIME_LARGE = 5.0


class TestPerformanceSmall(unittest.TestCase):

    def test_perf_100_lines_10_keys(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            for i in range(10):
                c.write(f"k{i}=v{i}\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            for _ in range(100):
                t.write("k0k1k2k3k4\n")
            t.flush()
            txt = t.name
        start = time.perf_counter()
        out = process_file(cfg, txt)
        elapsed = time.perf_counter() - start
        self.assertLess(elapsed, MAX_TIME_SMALL, msg=f"Took {elapsed:.3f}s")
        self.assertEqual(len(out.splitlines()), 100)

    def test_perf_1000_lines_single_key(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            c.write("a=z\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            for _ in range(1000):
                t.write("aaaa\n")
            t.flush()
            txt = t.name
        start = time.perf_counter()
        out = process_file(cfg, txt)
        elapsed = time.perf_counter() - start
        self.assertLess(elapsed, MAX_TIME_SMALL)
        self.assertEqual(len(out.splitlines()), 1000)


class TestPerformanceMedium(unittest.TestCase):

    def test_perf_10k_lines_50_keys(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            for i in range(50):
                c.write(f"key{i}=val{i}\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            line = "key0key1key2\n"
            for _ in range(10_000):
                t.write(line)
            t.flush()
            txt = t.name
        start = time.perf_counter()
        out = process_file(cfg, txt)
        elapsed = time.perf_counter() - start
        self.assertLess(elapsed, MAX_TIME_MEDIUM, msg=f"Took {elapsed:.3f}s")
        self.assertEqual(len(out.splitlines()), 10_000)


class TestPerformanceLarge(unittest.TestCase):

    def test_perf_50k_lines_100_keys(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cfg", delete=False) as c:
            for i in range(100):
                c.write(f"k{i}=v{i}\n")
            c.flush()
            cfg = c.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as t:
            line = "k0k1k2\n"
            for _ in range(50_000):
                t.write(line)
            t.flush()
            txt = t.name
        start = time.perf_counter()
        out = process_file(cfg, txt)
        elapsed = time.perf_counter() - start
        self.assertLess(elapsed, MAX_TIME_LARGE, msg=f"Took {elapsed:.3f}s")
        self.assertEqual(len(out.splitlines()), 50_000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
