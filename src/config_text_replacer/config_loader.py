from pathlib import Path
from .errors import ConfigError

def load_config(config_path: str, logger=None) -> list[tuple[str, str]]:
    path = Path(config_path)
    if not path.exists():
        if logger:
            logger.error(f"Config file not found: {config_path}")
        raise ConfigError(f"Config file not found: {config_path}")

    pairs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or "=" not in stripped:
            continue
        key, _, value = stripped.partition("=")
        key, value = key.strip(), value.strip()
        if key:
            pairs.append((key, value))
    if not pairs:
        raise ConfigError("Config file has no valid key=value pairs")

    if logger:
        logger.debug(f"Loaded {len(pairs)} pairs from {config_path}")
    return pairs
