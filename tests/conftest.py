# tests/conftest.py
import sys
from pathlib import Path
import tempfile
import pytest
from contextlib import contextmanager


ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DATA = ROOT / "data"


@pytest.fixture(scope="session")
def data_dir():
    return DATA

@contextmanager
def temp_file(contents: str, suffix: str):
    """
    Create a temporary file with given contents and cleanup after use.
    """
    f = tempfile.NamedTemporaryFile(mode="w+", suffix=suffix, delete=False)
    try:
        f.write(contents)
        f.flush()
        f.seek(0)
        yield f
    finally:
        f.close()
        Path(f.name).unlink(missing_ok=True)

@pytest.fixture
def temp_config():
    @contextmanager
    def _make(contents: str):
        with temp_file(contents, suffix=".cfg") as f:
            yield f
    return _make

@pytest.fixture
def temp_text():
    @contextmanager
    def _make(contents: str):
        with temp_file(contents, suffix=".txt") as f:
            yield f
    return _make