"""Chat operations retain the local library's scope and optimistic control fence."""
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock

import pytest

from agent.chat.common.state import ExecutionControl
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID
from server.service.chat_tools import ToolContext
from tests.server.test_desktop_pipeline import _fixture_movie


@pytest.fixture
def local_tools(tmp_path, monkeypatch):
    pytest.importorskip("sqlite_vec")
    from server.desktop.app import Application
    from server.desktop.chat_tools import DesktopChatTools
    from server.mq.video_parse_consumer import VideoParseConsumer

    # Imports create real pending tasks; controls need no model or running consumer.
    monkeypatch.setattr(VideoParseConsumer, "start", lambda self: None)
    root = tmp_path / "library"
    root.mkdir()
    example = Path(__file__).resolve().parents[2] / "deploy/cloud/models.example.yaml"
    (root / "models.yaml").write_bytes(example.read_bytes())
    app = Application(root, {"ARK_API_KEY": "fixture", "DEEPSEEK_API_KEY": "fixture"})
    execution = DesktopChatTools(app)
    context = ToolContext(
        tenant_id=DEFAULT_LOCAL_TENANT_ID,
        permissions=frozenset({"library.read", "library.write", "video.import", "parse.manage"}),
        control=ExecutionControl(None),
    )
    source = tmp_path / "fixture.mp4"
    _fixture_movie(source)
    try:
        yield app, execution, context, source
    finally:
        execution.close()
        app.call("close", {})


def test_parse_control_rejects_old_version_and_lease_without_changing_state(local_tools):
    app, execution, context, source = local_tools
    series = app.library.create_series("版本检查")
    imported = app.library.import_file(source, series_id=series.series_id, episode_order=1,
                                       idempotency_key="stale-control")
    task_id = imported.video_parse_task_id
    before = execution.parse_status(task_id, context)
    paused = execution.registry.invoke("control_parse", {
        "task_id": task_id, "action": "pause", "version": before["version"],
        "lease_version": before["leaseVersion"],
    }, context)
    assert paused.success and paused.payload["paused"]
    current = paused.payload
    assert current["leaseVersion"] > before["leaseVersion"]

    for version, lease in ((before["version"], before["leaseVersion"]),
                           (current["version"] + 1, current["leaseVersion"])):
        rejected = execution.registry.invoke("control_parse", {
            "task_id": task_id, "action": "resume", "version": version, "lease_version": lease,
        }, context)
        assert not rejected.success
        assert rejected.payload["error"]["code"] == "OPERATION_REJECTED"
        unchanged = execution.parse_status(task_id, context)
        assert unchanged["paused"]
        assert (unchanged["version"], unchanged["leaseVersion"]) == (current["version"], current["leaseVersion"])

    resumed = execution.registry.invoke("control_parse", {
        "task_id": task_id, "action": "resume", "version": current["version"],
        "lease_version": current["leaseVersion"],
    }, context)
    assert resumed.success and not resumed.payload["paused"]


def test_parse_control_keeps_transaction_fence_after_precheck(local_tools, monkeypatch):
    app, execution, context, source = local_tools
    series = app.library.create_series("并发检查")
    imported = app.library.import_file(source, series_id=series.series_id, episode_order=1,
                                       idempotency_key="racing-control")
    task_id = imported.video_parse_task_id
    before = execution.parse_status(task_id, context)
    original_call = app.call
    competing = []

    def pause_after_precheck(action, arguments):
        if action == "pause" and not competing:
            competing.append(app.library.set_paused(
                task_id, paused=True, expected_version=before["version"],
                expected_lease_version=before["leaseVersion"],
            ).task)
        return original_call(action, arguments)

    monkeypatch.setattr(app, "call", pause_after_precheck)
    rejected = execution.registry.invoke("control_parse", {
        "task_id": task_id, "action": "resume", "version": before["version"],
        "lease_version": before["leaseVersion"],
    }, context)
    assert not rejected.success and rejected.payload["error"]["code"] == "OPERATION_REJECTED"
    assert len(competing) == 1
    after = execution.parse_status(task_id, context)
    assert after["paused"] and after["leaseVersion"] == competing[0].lease_version


def test_selected_series_scope_applies_to_direct_calls_and_download_listing(local_tools, monkeypatch):
    app, execution, context, source = local_tools
    selected = app.library.create_series("当前范围")
    other = app.library.create_series("其他范围")
    imported = app.library.import_file(source, series_id=other.series_id, episode_order=1,
                                       idempotency_key="outside-scope")
    before = execution.parse_status(imported.video_parse_task_id, context)
    context = replace(context, series_ids=frozenset({selected.series_id}))
    downloads = Mock()
    downloads.close.side_effect = execution.downloads.close
    receipts = [
        {"task_id": "selected-download", "series_id": selected.series_id, "state": "IMPORTED"},
        {"task_id": "other-download", "series_id": other.series_id, "state": "IMPORTED"},
    ]
    downloads.list.return_value = receipts
    downloads.get.side_effect = lambda task_id: next(row for row in receipts if row["task_id"] == task_id)
    monkeypatch.setattr(execution, "downloads", downloads)
    calls = [
        ("download_video", {"url": "https://www.bilibili.com/video/BV1nx411u79K", "series_id": other.series_id}),
        ("get_download_status", {"task_id": "other-download"}),
        ("control_download", {"task_id": "other-download", "action": "cancel"}),
        ("get_parse_status", {"task_id": imported.video_parse_task_id}),
        ("control_parse", {"task_id": imported.video_parse_task_id, "action": "pause",
                           "version": before["version"], "lease_version": before["leaseVersion"]}),
    ]
    for name, arguments in calls:
        rejected = execution.registry.invoke(name, arguments, context)
        assert not rejected.success and rejected.payload["error"]["code"] == "OPERATION_REJECTED"
        assert "素材范围" in rejected.payload["error"]["message"]
    downloads.start.assert_not_called()
    downloads.cancel.assert_not_called()
    downloads.retry.assert_not_called()
    after = app.call("taskDetail", {"id": imported.video_parse_task_id})
    assert (after["paused"], after["version"], after["leaseVersion"]) == (
        before["paused"], before["version"], before["leaseVersion"],
    )
    listed = execution.registry.invoke("list_downloads", {}, context)
    assert listed.success and listed.payload == {"downloads": receipts[:1], "next_offset": None}
    visible = execution.registry.invoke("get_download_status", {"task_id": "selected-download"}, context)
    assert visible.success and visible.payload == receipts[0]
