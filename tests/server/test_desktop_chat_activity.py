"""Window polling reads only an executor already owned by this Application."""
from types import SimpleNamespace

from server.desktop.app import Application


def test_chat_activity_is_lazy_and_tracks_accepted_downloads(tmp_path):
    application = Application(tmp_path / "library", {})
    try:
        assert application.call("chatActivity", {}) == {"downloadsActive": False}
        assert application._chat_execution is None
        rows = []
        application._chat_execution = SimpleNamespace(downloads=SimpleNamespace(list=lambda: list(rows)), close=lambda: None)
        assert application.call("chatActivity", {}) == {"downloadsActive": False}
        for status in ("QUEUED", "DOWNLOADING", "IMPORTING", "CANCELLING"):
            rows[:] = [{"state": status}]
            assert application.call("chatActivity", {}) == {"downloadsActive": True}
        rows[:] = [{"state": status} for status in ("IMPORTED", "FAILED", "CANCELLED")]
        assert application.call("chatActivity", {}) == {"downloadsActive": False}
    finally:
        application.call("close", {})
