"""Chat imports become visible without reopening an initially empty native library."""
from threading import Event
from time import monotonic, sleep

import pytest
from PySide6.QtCore import QCoreApplication

from desktop.qt_controller import Workspace


@pytest.mark.parametrize("outcome", ["imported", "failed", "cancelled_after_leaving"])
def test_chat_and_accepted_download_refresh_empty_library_until_terminal(tmp_path, monkeypatch, outcome):
    from desktop import qt_controller
    app = QCoreApplication.instance() or QCoreApplication([])
    workspace = Workspace(tmp_path)
    workspace._set("ready", True)
    workspace._set("watchModelReady", True)
    workspace._watch_video, workspace._chat_scope = "@library", []
    entered, release = Event(), Event()
    state = {"series": [], "jobs": [], "active": False}
    snapshots = []

    def request(action, **args):
        if action == "askLibrary":
            state["series"] = [{"id": "new", "title": "Chat 新建系列", "posterID": "", "count": 0}]
            state["active"] = True
            entered.set()
            assert release.wait(5)
            return {"text": "已接受后台下载。", "positionMs": 0}
        if action == "chatActivity":
            snapshots.append(state["active"])
            return {"downloadsActive": state["active"]}
        if action == "seriesList":
            return [dict(row) for row in state["series"]]
        if action == "tasks":
            return [dict(row) for row in state["jobs"]]
        raise AssertionError(action)

    def wait(predicate):
        deadline = monotonic() + 5
        while not predicate():
            app.processEvents()
            assert not workspace.error, workspace.error
            assert monotonic() < deadline
            sleep(.005)

    monkeypatch.setattr(qt_controller, "_request", request)
    try:
        assert workspace.askWatch("下载到新系列", 0)
        wait(entered.is_set)
        assert workspace.series == workspace.jobs == []
        if outcome == "cancelled_after_leaving":
            # No snapshot has run yet; the stale turn's completion must still refresh.
            workspace.leaveWatch()
        else:
            workspace._poll_jobs()
            wait(lambda: bool(workspace.series) and not workspace.refreshing)
            assert workspace.watchBusy and workspace.jobs == []
        release.set()
        wait(lambda: not workspace.watchBusy and bool(workspace.series) and not workspace.refreshing)
        assert workspace._chat_downloads_active and snapshots[-1] is True
        if outcome == "imported":
            state["series"][0]["count"] = 1
            state["jobs"] = [{"id": "parse", "latest": True, "paused": False, "status": "COMPLETE"}]
        state["active"] = False
        workspace._poll_jobs()
        wait(lambda: not workspace.refreshing and not workspace._chat_downloads_active)
        if outcome == "imported":
            assert workspace.series[0]["count"] == 1 and workspace.jobs[0]["status"] == "COMPLETE"
        else:
            assert workspace.jobs == []
        count = len(snapshots)
        workspace._poll_jobs()
        app.processEvents()
        assert len(snapshots) == count, "Terminal downloads must not keep polling idle libraries"
    finally:
        release.set()
        workspace.shutdown()


def test_snapshot_reads_download_activity_before_rows_to_keep_final_import(tmp_path, monkeypatch):
    from desktop import qt_controller
    calls = []
    def request(action, **args):
        calls.append(action)
        if action == "chatActivity":
            return {"downloadsActive": False}
        if action == "seriesList":
            return [{"id": "imported", "posterID": ""}]
        if action == "tasks":
            return []
        raise AssertionError(action)
    monkeypatch.setattr(qt_controller, "_request", request)
    series, jobs, children, active = qt_controller._snapshot(set())
    assert calls == ["chatActivity", "seriesList", "tasks"]
    assert series[0]["id"] == "imported" and not active and jobs == [] and children == {}
