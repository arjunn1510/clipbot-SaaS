from collections.abc import Iterator

import pytest

from clipbot import commentary, transcribe
from clipbot.config import get_settings


@pytest.fixture(autouse=True)
def _fresh_caches() -> Iterator[None]:
    """Settings and clients are cached per process; reset them so env changes in a test apply."""
    for cached in (get_settings, commentary.get_client, transcribe.get_model):
        cached.cache_clear()
    yield
    for cached in (get_settings, commentary.get_client, transcribe.get_model):
        cached.cache_clear()
