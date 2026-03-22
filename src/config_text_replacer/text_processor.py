import re
from pathlib import Path
from .config_loader import load_config
from .errors import FileError, ReplacementError


def find_non_overlapping_matches(text: str, pairs: list[tuple[str, str]], logger=None) -> list[tuple[int, int, str, str]]:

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

    if logger:
        logger.debug(f"Found {len(matches)} matches in line: '{text.strip()[:50]}'")
    return matches


def replace_line(line: str, pairs: list[tuple[str, str]], logger=None) -> tuple[str, int]:
 
    matches = find_non_overlapping_matches(line, pairs, logger)
    if not matches:
        if logger:
            logger.debug(f"No matches in line: '{line.strip()[:50]}'")
        return line, 0

    chars = list(line)
    total_replaced = 0
    for start, end, key, value in reversed(matches):
        total_replaced += end - start
        chars[start:end] = value

    new_line = "".join(chars)
    if logger:
        logger.debug(f"Replaced {total_replaced} chars in line: '{line.strip()[:50]}' → '{new_line.strip()[:50]}'")
    return new_line, total_replaced


def process_file(config_path: str, text_path: str, logger=None) -> str:

    path = Path(text_path)
    if not path.exists():
        raise FileError(f"Text file not found: {text_path}")

    pairs = load_config(config_path, logger)
    if not pairs:
        raise ReplacementError("Config file has no valid key=value pairs")

    lines = path.read_text(encoding="utf-8").splitlines()
    changed, unchanged = [], []

    for i, line in enumerate(lines):
        new_line, count = replace_line(line, pairs, logger)
        if count > 0:
            changed.append((new_line, count))
        else:
            unchanged.append((new_line, i))

    changed.sort(key=lambda x: -x[1])
    result_lines = [line for line, _ in changed] + [line for line, _ in unchanged]
    result_text = "\n".join(result_lines)

    if logger:
        logger.info(
            f"Processed {len(lines)} lines: {len(changed)} changed, {len(unchanged)} unchanged"
        )
    return result_text
