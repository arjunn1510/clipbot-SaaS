import logging


def setup_logging(level: int = logging.INFO) -> None:
    """Configure the root logger once for the API and CLI entry points."""
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
