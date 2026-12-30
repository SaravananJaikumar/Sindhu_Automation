import os
import pytest

AUTH_FILE = os.path.join(os.path.dirname(__file__), "auth", "impact_auth.json")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    if not os.path.exists(AUTH_FILE):
        pytest.exit(f"Session file not found: {AUTH_FILE}. Run save_session.py first.")
    return {**browser_context_args, "storage_state": AUTH_FILE}