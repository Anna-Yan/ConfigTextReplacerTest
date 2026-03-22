import sys
import logging
from .text_processor import process_file
from .errors import ConfigError, FileError, ReplacementError


def main() -> int:
    logger = logging.getLogger("config_text_replacer")
    logging.basicConfig(
        level=logging.INFO,
        format="[%(levelname)s] %(message)s"
    )

    if len(sys.argv) != 3:
        usage_msg = "Usage: python config_text_replacer.py <config_file> <text_file>"
        logger.error(usage_msg)
        return 2

    config_path, text_path = sys.argv[1], sys.argv[2]
    logger.info(f"Starting text replacement: config='{config_path}', text='{text_path}'")

    try:
        output = process_file(config_path, text_path, logger)
        print(output)
        logger.info("Processing completed successfully.")
        return 0

    except ConfigError as e:
        logger.error(f"Configuration error: {e}")
        print(e, file=sys.stderr)
        return e.code if hasattr(e, "code") else 1

    except FileError as e:
        logger.error(f"File error: {e}")
        print(e, file=sys.stderr)
        return e.code if hasattr(e, "code") else 2

    except ReplacementError as e:
        logger.error(f"Replacement error: {e}")
        print(e, file=sys.stderr)
        return e.code if hasattr(e, "code") else 3

    except Exception as e:
        logger.exception("Unexpected error occurred:")
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 99


if __name__ == "__main__":
    sys.exit(main())
