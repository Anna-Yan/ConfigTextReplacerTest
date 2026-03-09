#!/usr/bin/env python3

import re
import sys
from pathlib import Path


def load_config(config_path: str) -> list[tuple[str, str]]:
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    pairs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if key:
            pairs.append((key, value))
    return pairs


def find_non_overlapping_matches(text: str, pairs: list[tuple[str, str]]) -> list[tuple[int, int, str, str]]:
    if not pairs:
        return []
    key_to_value = dict(pairs)
    sorted_keys = sorted(key_to_value.keys(), key=len, reverse=True)
    pattern = re.compile("|".join(re.escape(k) for k in sorted_keys))
    matches = []
    pos = 0
    while pos < len(text):
        m = pattern.search(text, pos)
        if not m:
            break
        key = m.group(0)
        value = key_to_value[key]
        matches.append((m.start(), m.end(), key, value))
        pos = m.end()
    return matches


def replace_line(line: str, pairs: list[tuple[str, str]]) -> tuple[str, int]:
    matches = find_non_overlapping_matches(line, pairs)
    if not matches:
        return line, 0
    chars = list(line)
    total_replaced = 0
    for start, end, key, value in reversed(matches):
        total_replaced += end - start
        chars[start:end] = value
    return "".join(chars), total_replaced


def process_file(config_path: str, text_path: str) -> str:
    path = Path(text_path)
    if not path.exists():
        raise FileNotFoundError(f"Text file not found: {text_path}")

    pairs = load_config(config_path)
    if not pairs:
        raise ValueError("Config file has no valid key=value pairs")

    lines = path.read_text(encoding="utf-8").splitlines()
    changed = []
    unchanged = []

    for i, line in enumerate(lines):
        new_line, count = replace_line(line, pairs)
        if count > 0:
            changed.append((new_line, count))
        else:
            unchanged.append((new_line, i))

    changed.sort(key=lambda x: -x[1])
    result_lines = [line for line, _ in changed] + [line for line, _ in unchanged]
    return "\n".join(result_lines)


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python config_text_replacer.py <config_file> <text_file>", file=sys.stderr)
        return 2
    config_path, text_path = sys.argv[1], sys.argv[2]
    try:
        output = process_file(config_path, text_path)
        print(output)
        return 0
    except FileNotFoundError as e:
        print(str(e), file=sys.stderr)
        return 1
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
