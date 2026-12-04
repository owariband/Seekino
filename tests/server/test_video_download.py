import sys
from threading import Event
from time import monotonic, sleep
from types import SimpleNamespace

import pytest

from server.service.video_download import DownloadedVideo, DownloadFailure, VideoDownloads, bilibili_video_url, download_bilibili, remux_video


URL = "https://www.bilibili.com/video/BV1nx411u79K"


def wait(service, task, *states):
    deadline = monotonic() + 3
    while monotonic() < deadline:
        receipt = service.get(task["task_id"])
        if receipt["state"] in states:
            return receipt
        sleep(.005)
    pytest.fail(f"Download did not reach {states}: {receipt}")


def downloaded(url, directory, check, progress, maximum_bytes):
    check()
    path = directory / "video.mp4"
    path.write_bytes(b"media")
    progress(.5)
    return DownloadedVideo(path, "测试视频", 1000)


@pytest.mark.parametrize("value, expected", [
    (URL, URL), ("BV1nx411u79K", URL),
    (URL + "/?p=2&spm_id_from=333.337.search-card.all.click", URL + "?p=2"),
    ("https://m.bilibili.com/video/av123", "https://www.bilibili.com/video/av123"),
    ("https://www.bilibili.com/en/video/BV1Cc411i7yS/", "https://www.bilibili.com/video/BV1Cc411i7yS"),
])
def test_single_source_normalization(value, expected):
    assert bilibili_video_url(value) == expected


@pytest.mark.parametrize("url", [
    "file:///tmp/a.mp4", "http://www.bilibili.com/video/BV1nx411u79K",
    "https://bilibili.com.evil.invalid/video/BV1nx411u79K", "https://127.0.0.1/video/BV1nx411u79K",
    "https://user:pass@www.bilibili.com/video/BV1nx411u79K", "https://www.bilibili.com:44/video/BV1nx411u79K",
    "https://www.bilibili.com/video/BV1nx411u79K\\anything", URL + "\n", URL + "?p=0",
    URL + "?p=1&p=2", "https://www.bilibili.com/medialist/play/1", "https://b23.tv/abc", None,
])
def test_reject_arbitrary_sources(url):
    with pytest.raises(ValueError):
        bilibili_video_url(url)


def test_download_import_receipt_and_duplicate_suppression(tmp_path):
    calls = []

    def import_video(path, series, episode, *, idempotency_key):
        calls.append((path.read_bytes(), series, episode, idempotency_key))
        return {"videoID": "video-1", "videoParseTaskID": "parse-1"}

    service = VideoDownloads(tmp_path, import_video, lambda series: None, downloader=downloaded)
    try:
        first = service.start(URL, "series-1", 2)
        result = wait(service, first, "IMPORTED")
        assert result["video_id"] == "video-1"
        assert result["parse_task_id"] == "parse-1"
        assert result["title"] == "测试视频"
        assert result["persistent"] is False
        assert service.start(URL + "?spm_id_from=x", "series-1", 2)["task_id"] == first["task_id"]
        assert service.retry(first["task_id"])["state"] == "IMPORTED"
        assert service.cancel(first["task_id"])["state"] == "IMPORTED"
        assert calls == [(b"media", "series-1", 2, "chat-download:" + first["task_id"])]
    finally:
        service.close()
    assert not list(tmp_path.iterdir())


def test_import_failure_retains_download_and_retry_key(tmp_path):
    calls, downloads = [], []

    def download(*args):
        downloads.append(1)
        return downloaded(*args)

    def import_video(path, series, episode, *, idempotency_key):
        calls.append(idempotency_key)
        if len(calls) == 1:
            raise RuntimeError("secret file /Users/private key abc")
        return {"video_id": "v", "parse_task_id": "p"}

    service = VideoDownloads(tmp_path, import_video, lambda series: None, downloader=download)
    try:
        task = service.start(URL, "s")
        failure = wait(service, task, "FAILED")
        assert failure["error"]["code"] == "IMPORT_FAILED"
        assert "secret" not in str(failure)
        service.retry(task["task_id"])
        wait(service, task, "IMPORTED")
        assert len(downloads) == 1
        assert calls[0] == calls[1]
    finally:
        service.close()


def test_postcommit_exception_retry_reuses_committed_receipt(tmp_path):
    committed, calls = {}, []

    def import_video(path, series, episode, *, idempotency_key):
        calls.append(idempotency_key)
        if idempotency_key not in committed:
            committed[idempotency_key] = {"videoID": "same-video", "videoParseTaskID": "same-task"}
            raise RuntimeError("connection lost after commit")
        return committed[idempotency_key]

    service = VideoDownloads(tmp_path, import_video, lambda s: None, downloader=downloaded)
    try:
        task = service.start(URL, "s")
        wait(service, task, "FAILED")
        service.retry(task["task_id"])
        result = wait(service, task, "IMPORTED")
        assert (result["video_id"], result["parse_task_id"]) == ("same-video", "same-task")
        assert len(committed) == 1 and calls[0] == calls[1]
    finally:
        service.close()


def test_list_recovers_lost_task_receipts_without_exposing_mutable_state(tmp_path):
    def fail_import(*args, **kwargs):
        raise ValueError("configuration")

    service = VideoDownloads(tmp_path, fail_import, lambda s: None, downloader=downloaded)
    try:
        task = service.start(URL, "s")
        wait(service, task, "FAILED")
        receipts = service.list()
        assert [receipt["task_id"] for receipt in receipts] == [task["task_id"]]
        receipts[0]["error"]["message"] = "mutated"
        receipts[0]["state"] = "IMPORTED"
        assert service.get(task["task_id"])["state"] == "FAILED"
        assert service.get(task["task_id"])["error"]["message"] != "mutated"
    finally:
        service.close()


def test_cancel_active_download_never_imports_then_retry(tmp_path):
    started, calls = Event(), []
    attempts = 0

    def download(*args):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            started.set()
            while True:
                args[2]()
                sleep(.001)
        return downloaded(*args)

    def import_video(*args, **kwargs):
        calls.append(1)
        return {"videoID": "v", "videoParseTaskID": "p"}

    service = VideoDownloads(tmp_path, import_video, lambda series: None, downloader=download)
    try:
        task = service.start(URL, "s")
        assert started.wait(1)
        assert service.cancel(task["task_id"])["state"] == "CANCELLING"
        wait(service, task, "CANCELLED")
        assert not calls
        service.retry(task["task_id"])
        wait(service, task, "IMPORTED")
        assert calls == [1]
    finally:
        service.close()


def test_cancel_during_import_does_not_misreport_commit(tmp_path):
    entered, finish = Event(), Event()

    def import_video(*args, **kwargs):
        entered.set()
        assert finish.wait(2)
        return {"videoID": "v", "videoParseTaskID": "p"}

    service = VideoDownloads(tmp_path, import_video, lambda series: None, downloader=downloaded)
    try:
        task = service.start(URL, "s")
        assert entered.wait(1)
        with pytest.raises(ValueError, match="正在提交"):
            service.cancel(task["task_id"])
        finish.set()
        assert wait(service, task, "IMPORTED")["video_id"] == "v"
    finally:
        finish.set()
        service.close()


def test_timeout_and_size_limits_never_import(tmp_path):
    def timeout(url, directory, check, progress, maximum_bytes):
        sleep(.025)
        check()

    def forbidden_import(*args, **kwargs):
        pytest.fail("Rejected download reached import")

    for index, (download, limit, timeout_seconds, code) in enumerate([
        (timeout, 100, .005, "DOWNLOAD_TIMEOUT"),
        (downloaded, 2, 30, "DOWNLOAD_SIZE_LIMIT"),
    ]):
        service = VideoDownloads(tmp_path / str(index), forbidden_import, lambda s: None,
                                 downloader=download, maximum_bytes=limit, timeout_seconds=timeout_seconds)
        try:
            result = wait(service, service.start(URL, "s"), "FAILED")
            assert result["error"]["code"] == code
        finally:
            service.close()


def test_path_escape_and_symlink_rejected(tmp_path):
    outside = tmp_path / "outside.mp4"
    outside.write_bytes(b"media")

    def download(url, directory, *args):
        path = directory / "video.mp4"
        path.symlink_to(outside)
        return DownloadedVideo(path, "escape", 1000)

    service = VideoDownloads(tmp_path / "downloads", lambda *a, **k: pytest.fail("escaped import"), lambda s: None,
                             downloader=download)
    try:
        result = wait(service, service.start(URL, "s"), "FAILED")
        assert result["error"]["code"] == "INVALID_DOWNLOAD"
    finally:
        service.close()
    assert outside.read_bytes() == b"media"


def test_unknown_tasks_closed_service_and_limit(tmp_path):
    service = VideoDownloads(tmp_path, lambda *a, **k: {"videoID": "v", "videoParseTaskID": "p"},
                             lambda s: None, downloader=downloaded, maximum_tasks=1)
    try:
        for operation in (service.get, service.retry, service.cancel):
            with pytest.raises(ValueError, match="不存在"):
                operation("../outside")
        wait(service, service.start(URL, "s"), "IMPORTED")
        with pytest.raises(ValueError, match="上限"):
            service.start(URL, "other")
    finally:
        service.close()
    with pytest.raises(ValueError, match="关闭"):
        service.start(URL, "s")


def test_pyav_remux_preserves_separate_video_and_audio_without_subprocess(tmp_path, monkeypatch):
    import av
    import subprocess

    video, audio = tmp_path / "video.mp4", tmp_path / "audio.m4a"
    with av.open(str(video), "w") as out:
        stream = out.add_stream("libx264", rate=10)
        stream.width, stream.height, stream.pix_fmt = 16, 16, "yuv420p"
        for i in range(10):
            frame = av.VideoFrame(16, 16, "yuv420p")
            frame.pts = i
            for plane in frame.planes:
                plane.update(bytes(plane.buffer_size))
            for packet in stream.encode(frame):
                out.mux(packet)
        for packet in stream.encode():
            out.mux(packet)
    with av.open(str(audio), "w") as out:
        stream = out.add_stream("aac", rate=48000)
        stream.layout = "mono"
        for i in range(48):
            frame = av.AudioFrame(format="fltp", layout="mono", samples=1024)
            frame.sample_rate, frame.pts = 48000, i * 1024
            for plane in frame.planes:
                plane.update(bytes(plane.buffer_size))
            for packet in stream.encode(frame):
                out.mux(packet)
        for packet in stream.encode():
            out.mux(packet)
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: pytest.fail("unexpected subprocess"))
    result = tmp_path / "combined.mp4"
    checks = []
    remux_video([video, audio], result, lambda: checks.append(1), 1024 * 1024)
    with av.open(str(result)) as container:
        assert len(container.streams.video) == len(container.streams.audio) == 1
        assert len(list(container.decode(video=0))) == 10
    assert checks


def fake_ytdlp(monkeypatch, info):
    calls = []

    class Downloader:
        def __init__(self, options):
            calls.append(("options", options))
        def __enter__(self):
            return self
        def __exit__(self, *_):
            pass
        def extract_info(self, url, **kwargs):
            calls.append(("extract", url, kwargs))
            return info
        def dl(self, filename, details):
            from pathlib import Path
            calls.append(("download", filename, details))
            Path(filename).write_bytes(b"stream")
            return True, True

    monkeypatch.setitem(sys.modules, "yt_dlp", SimpleNamespace(YoutubeDL=Downloader))
    return calls


def test_extract_download_never_invokes_merger_or_generic_extractor(tmp_path, monkeypatch):
    from server.service import video_download
    from engine.common.pyav_media import PyAVMedia

    calls = fake_ytdlp(monkeypatch, {
        "id": "BV1nx411u79K", "title": "公开视频", "requested_formats": [
            {"url": "https://upos-sz-mirror.bilivideo.com/video", "protocol": "https", "vcodec": "avc1", "acodec": "none"},
            {"url": "https://upos-sz-mirror.bilivideo.com/audio", "protocol": "https", "vcodec": "none", "acodec": "aac"},
        ],
    })
    def remux(paths, output, check, maximum_bytes):
        assert len(paths) == 2 and all(path.read_bytes() == b"stream" for path in paths)
        output.write_bytes(b"combined")
    monkeypatch.setattr(video_download, "remux_video", remux)
    monkeypatch.setattr(PyAVMedia, "probe_duration", lambda *a, **k: 2000)
    result = download_bilibili(URL, tmp_path, lambda: None, lambda _: None, 100)
    assert result.path.read_bytes() == b"combined"
    assert result.duration_ms == 2000
    assert calls[1] == ("extract", URL, {"download": False, "ie_key": "BiliBili"})
    options = calls[0][1]
    assert options["fixup"] == "never" and options["postprocessors"] == []
    assert all("requested_formats" not in call[2] for call in calls if call[0] == "download")


@pytest.mark.parametrize("media_url,protocol", [
    ("http://upos.bilivideo.com/video", "http"),
    ("https://evil.invalid/video", "https"),
    ("https://bilivideo.com.evil.invalid/video", "https"),
    ("https://user:pass@upos.bilivideo.com/video", "https"),
    ("https://127.0.0.1/video", "https"),
    ("https://upos.bilivideo.com/video", "m3u8_native"),
])
def test_unsupported_media_sources_never_reach_downloader(tmp_path, monkeypatch, media_url, protocol):
    calls = fake_ytdlp(monkeypatch, {"id": "bv", "url": media_url, "protocol": protocol})
    with pytest.raises(DownloadFailure) as failure:
        download_bilibili(URL, tmp_path, lambda: None, lambda _: None, 100)
    assert failure.value.code == "UNSUPPORTED_FORMAT"
    assert all(call[0] != "download" for call in calls)


def test_metadata_size_limit_prevents_any_download(tmp_path, monkeypatch):
    calls = fake_ytdlp(monkeypatch, {"id": "bv", "url": "https://upos.bilivideo.com/video", "protocol": "https", "filesize": 101})
    with pytest.raises(DownloadFailure) as failure:
        download_bilibili(URL, tmp_path, lambda: None, lambda _: None, 100)
    assert failure.value.code == "DOWNLOAD_SIZE_LIMIT"
    assert all(call[0] != "download" for call in calls)
