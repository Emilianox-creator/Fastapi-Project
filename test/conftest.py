import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-only-secret-key")
from test.utils.utils import test_todo, test_user  # noqa: F401
