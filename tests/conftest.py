import os
import tempfile
from pathlib import Path

import pytest

from ibrs.config import Settings


@pytest.fixture
def settings():
    return Settings(ANTHROPIC_API_KEY="test-key")


@pytest.fixture
def sample_repo(tmp_path):
    """Create a minimal Python repo for testing."""
    (tmp_path / "app.py").write_text(
        'from models import User\n'
        'from utils import validate\n\n'
        'def get_user(user_id: int) -> User:\n'
        '    user = User.find(user_id)\n'
        '    validate(user)\n'
        '    return user\n\n'
        'def list_users() -> list:\n'
        '    return User.all()\n'
    )
    (tmp_path / "models.py").write_text(
        'class User:\n'
        '    def __init__(self, id: int, name: str):\n'
        '        self.id = id\n'
        '        self.name = name\n\n'
        '    @classmethod\n'
        '    def find(cls, user_id: int):\n'
        '        return cls(user_id, "test")\n\n'
        '    @classmethod\n'
        '    def all(cls):\n'
        '        return [cls(1, "alice"), cls(2, "bob")]\n'
    )
    (tmp_path / "utils.py").write_text(
        'import logging\n\n'
        'logger = logging.getLogger(__name__)\n\n'
        'def validate(obj):\n'
        '    if obj is None:\n'
        '        logger.error("Validation failed: object is None")\n'
        '        raise ValueError("Object cannot be None")\n'
        '    logger.info(f"Validated {obj}")\n'
        '    return True\n'
    )
    logs_dir = tmp_path / "logs"
    logs_dir.mkdir()
    (logs_dir / "app.log").write_text(
        '2026-01-15 10:00:01 INFO utils: Validated <User id=1>\n'
        '2026-01-15 10:00:02 ERROR utils: Validation failed: object is None\n'
        '2026-01-15 10:00:03 INFO utils: Validated <User id=2>\n'
        '2026-01-15 10:00:04 ERROR app: TypeError: NoneType has no attribute id\n'
    )
    return tmp_path


@pytest.fixture
def sample_log_file(sample_repo):
    return sample_repo / "logs" / "app.log"
