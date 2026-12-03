"""Terminated local uploads stop Chat retry without rotating an uncertain import key."""
from datetime import timedelta

import pytest

from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID
from server.desktop.chat_tools import DesktopChatTools
from server.mq.video_parse_consumer import VideoParseConsumer
from server.service.video_download import DownloadedVideo, DownloadFailure
from tests.server.test_desktop_chat_ingestion import _application, _application_existing
from tests.server.test_desktop_pipeline import _fixture_movie
from tests.server.test_video_download import URL, wait


@pytest.mark.parametrize("termination", ["expired", "cancelled"])
def test_expired_or_cancelled_upload_rejects_further_chat_retry(tmp_path, monkeypatch, termination):
    pytest.importorskip("sqlite_vec")
    monkeypatch.setattr(VideoParseConsumer, "start", lambda self: None)
    app = _application(tmp_path)
    execution = DesktopChatTools(app)
    app._chat_execution = execution

    def download(url, directory, check, progress, maximum_bytes):
        path = directory / "video.mp4"
        _fixture_movie(path)
        return DownloadedVideo(path, "fixture", 2000)

    execution.downloads._download = download
    uploads = app.library._video.uploads
    create_session, upload_segment = uploads.create_session, uploads.upload_segment
    accepted_keys = []

    def create(**kwargs):
        accepted_keys.append(kwargs["idempotency_key"])
        return create_session(**kwargs)

    def interrupted_segment(*args, **kwargs):
        raise OSError("fixture disk write failed")

    monkeypatch.setattr(uploads, "create_session", create)
    monkeypatch.setattr(uploads, "upload_segment", interrupted_segment)
    try:
        series = app.library.create_series("终止导入")
        task = execution.downloads.start(URL, series.series_id)
        failed = wait(execution.downloads, task, "FAILED")
        assert failed["error"]["code"] == "IMPORT_FAILED" and failed["error"]["retryable"]
        [upload] = uploads.list_sessions(tenant_id=DEFAULT_LOCAL_TENANT_ID, series_id=series.series_id)
        assert upload.status == "UPLOADING" and upload.video_id is None
        monkeypatch.setattr(uploads, "upload_segment", upload_segment)
        if termination == "expired":
            monkeypatch.setattr(uploads, "_clock", lambda: upload.expires_at + timedelta(seconds=1))
        else:
            app.library.delete_import(upload.upload_session_id)

        execution.downloads.retry(task["task_id"])
        terminal = wait(execution.downloads, task, "FAILED")
        assert terminal["error"]["code"] == "IMPORT_EXPIRED"
        assert terminal["error"]["retryable"] is False
        assert "核对素材库" in terminal["error"]["message"]
        assert "重新打开应用" in terminal["error"]["message"]
        assert accepted_keys == ["chat-download:" + task["task_id"]] * 2
        retained = uploads.get_session(upload.upload_session_id, tenant_id=DEFAULT_LOCAL_TENANT_ID)
        assert retained.status == "EXPIRED" and retained.video_id is None
        assert app.library.list_tasks() == [] and not app.library.series(series.series_id).videos

        with pytest.raises(DownloadFailure) as rejected:
            execution.downloads.retry(task["task_id"])
        assert rejected.value.code == "IMPORT_EXPIRED" and not rejected.value.retryable
        assert len(accepted_keys) == 2
        assert execution.downloads.start(URL, series.series_id) == terminal
    finally:
        app.call("close", {})

    # A new explicit request after reopening has its own key; the terminal key
    # and old task are never silently rotated into another import attempt.
    reopened = _application_existing(tmp_path / "library")
    replacement = DesktopChatTools(reopened)
    reopened._chat_execution = replacement
    replacement.downloads._download = download
    try:
        new_task = replacement.downloads.start(URL, series.series_id)
        completed = wait(replacement.downloads, new_task, "IMPORTED")
        assert completed["task_id"] != task["task_id"]
        assert len(reopened.library.series(series.series_id).videos) == 1
        assert len(reopened.library.list_tasks()) == 1
        assert reopened.library._video.uploads.get_session(
            upload.upload_session_id, tenant_id=DEFAULT_LOCAL_TENANT_ID,
        ).status == "EXPIRED"
    finally:
        reopened.call("close", {})
