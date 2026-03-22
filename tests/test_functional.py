import pytest
from pathlib import Path

from config_text_replacer.text_processor import process_file
from config_text_replacer.config_loader import load_config
from config_text_replacer.text_processor import replace_line

# -----------------------------
# Functional tests for requirements.
# -----------------------------
def test_REQ_config_key_value_pairs(temp_config):
    with temp_config("key1=val1\nkey2=val2\n") as cfg:
        pairs = load_config(cfg.name)
    assert pairs == [("key1", "val1"), ("key2", "val2")]

def test_REQ_replace_key_by_value():
    out, _ = replace_line("hello", [("he", "X"), ("l", "L")])
    assert out == "XLLo"

def test_REQ_non_overlapping_matches_only():
    out, _ = replace_line("aaaa", [("aa", "x")])
    assert out == "xx"

def test_REQ_sort_by_symbols_replaced_desc(temp_config, temp_text):
    with temp_config("a=z\n") as cfg, temp_text("a\naaaa\naa\n") as txt:
        out = process_file(cfg.name, txt.name)
    lines = out.splitlines()
    assert lines == ["zzzz", "zz", "z"]

def test_REQ_unchanged_lines_after_changed(temp_config, temp_text):
    with temp_config("a=z\n") as cfg, temp_text("xyz\na\n") as txt:
        out = process_file(cfg.name, txt.name)
    assert out.splitlines() == ["z", "xyz"]


@pytest.mark.parametrize(
    "cfg_name, txt_name, expected_len, must_contain",
    [
        ("sample_config.txt", "sample_text.txt", 4, ["jgreyk6hnze", "cnhjrfyjvth3nxr"]),
        ( "sample_config_big.txt", "sample_text_big.txt", 400, ["xyz pqw run", "THE AND FOR"]),
    ]
)
def test_sample_files(cfg_name, txt_name, expected_len, must_contain, data_dir):

        cfg = data_dir / cfg_name
        txt = data_dir / txt_name

        if not cfg.exists() or not txt.exists():
            pytest.skip("Sample files missing")

        out = process_file(str(cfg), str(txt))
        assert len(out.splitlines()) == expected_len
        for s in must_contain:
            assert s in out

# -----------------------------
# Functional tests for user scenarios.
# -----------------------------

@pytest.mark.parametrize(
    "config_file, text_file, expected_lines, check_in_output",
    [
        ("sample_config.txt", "sample_text.txt", 4, "b#sjcf_"),
        ("sample_config_big.txt", "sample_text_big.txt", 400, "xyz pqw run"),
    ]
)
def test_user_provides_sample_files(config_file, text_file, expected_lines, check_in_output, data_dir):
        cfg = data_dir / config_file
        txt = data_dir / text_file

        if not cfg.exists() or not txt.exists():
            pytest.skip("Sample files missing")
        
        out = process_file(str(cfg), str(txt))
        lines = out.splitlines()
        assert len(lines) == expected_lines
        assert check_in_output in out

def test_scenario_single_replacement_per_line(temp_config, temp_text):
    with temp_config("old=new\n") as cfg, temp_text("old\nold\n") as txt:
        out = process_file(cfg.name, txt.name)
    assert out.strip() == "new\nnew"

def test_scenario_no_matches_in_text(temp_config, temp_text):
    with temp_config("x=y\n") as cfg, temp_text("a\nb\nc\n") as txt:
        out = process_file(cfg.name, txt.name)
    assert out.splitlines() == ["a", "b", "c"]
