"""Bounded, process-scoped video downloads feeding the existing import service."""
from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import dataclass, field
from fractions import Fraction
import heapq
import math
from pathlib import Path
import re
import shutil
from threading import Event, RLock
from time import monotonic
from urllib.parse import parse_qs, urlencode, urlsplit
from uuid import uuid4


class DownloadFailure(ValueError):
    def __init__(self, code: str, message: str, *, retryable: bool = True):
        super().__init__(message)
        self.code = code
        self.retryable = retryable


def bilibili_video_url(value: str) -> str:
    """Accept one public video/page, never an arbitrary extractor or local path."""
    if not isinstance(value, str) or len(value) > 2048 or any(ord(c) <= 32 or c == "\\" for c in value):
        raise ValueError("请输入完整的 Bilibili 单视频 HTTPS 链接。")
    if re.fullmatch(r"BV[0-9A-Za-z]{10}|av[0-9]{1,20}", value):
        value = "https://www.bilibili.com/video/" + value
    try:
        parts = urlsplit(value)
        valid = (parts.scheme == "https" and parts.hostname in {"www.bilibili.com", "bilibili.com", "m.bilibili.com"}
                 and parts.username is None and parts.password is None and parts.port in {None, 443})
    except ValueError:
        valid = False
    match = re.fullmatch(r"/(?:en/)?video/(BV[0-9A-Za-z]{10}|av[0-9]{1,20})/?", parts.path) if valid else None
    if not match:
        raise ValueError("目前仅支持 Bilibili 单视频链接；请使用 bilibili.com/video/BV… 地址。")
    pages = parse_qs(parts.query).get("p", [])
    if pages and (len(pages) != 1 or not re.fullmatch(r"[1-9][0-9]{0,4}", pages[0])):
        raise ValueError("Bilibili 分 P 编号无效。")
    return "https://www.bilibili.com/video/" + match[1] + ("?" + urlencode({"p": pages[0]}) if pages else "")


@dataclass(frozen=True)
class DownloadedVideo:
    path: Path
    title: str
    duration_ms: int


@dataclass
class _Download:
    task_id: str
    source_url: str
    series_id: str
    episode: int | None
    state: str = "QUEUED"
    progress: float = 0.
    video_id: str | None = None
    parse_task_id: str | None = None
    title: str = ""
    duration_ms: int | None = None
    error: dict | None = None
    downloaded: DownloadedVideo | None = None
    cancel: Event = field(default_factory=Event)

    def receipt(self):
        return {name: getattr(self, name) for name in (
            "task_id", "source_url", "series_id", "episode", "state", "progress",
            "video_id", "parse_task_id", "title", "duration_ms",
        )} | {"error": dict(self.error) if self.error else None, "persistent": False}


class VideoDownloads:
    """The trusted application owns this service; tools cannot choose its paths/options.

    Download status is process-scoped. Import receives a stable idempotency key
    and the existing library remains the persistent source of video/task facts.
    """

    def __init__(self, root: Path, import_video: Callable, validate_series: Callable[[str], None], *,
                 downloader: Callable | None = None, timeout_seconds: float = 900,
                 maximum_bytes: int = 512 * 1024 * 1024, maximum_tasks: int = 128):
        if not math.isfinite(timeout_seconds) or timeout_seconds <= 0 or maximum_bytes <= 0 or maximum_tasks <= 0:
            raise ValueError("Download bounds must be positive")
        root = Path(root).absolute()
        if root.resolve() != root:
            raise ValueError("Download directory must not contain symbolic links")
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
        # Each service owns one directory; closing it never deletes another run's files.
        self._root = root / uuid4().hex
        self._root.mkdir(mode=0o700)
        self._import, self._validate_series = import_video, validate_series
        self._download = downloader or download_bilibili
        self._timeout, self._maximum_bytes, self._maximum_tasks = timeout_seconds, maximum_bytes, maximum_tasks
        self._tasks: dict[str, _Download] = {}
        self._lock = RLock()
        self._closed = False
        self._worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="SeekinoVideoDownload")

    def start(self, url: str, series_id: str, episode: int | None = None) -> dict:
        url = bilibili_video_url(url)
        if not isinstance(series_id, str) or not series_id.strip():
            raise ValueError("请选择导入的系列。")
        if episode is not None and (type(episode) is not int or not 0 < episode <= 2147483647):
            raise ValueError("集号必须是正整数。")
        self._validate_series(series_id)
        with self._lock:
            if self._closed:
                raise ValueError("下载服务已关闭。")
            for task in self._tasks.values():
                if (task.source_url, task.series_id, task.episode) == (url, series_id, episode):
                    return task.receipt()
            if len(self._tasks) >= self._maximum_tasks:
                raise ValueError("本次运行的下载任务已达上限，请完成现有任务后重新打开应用。")
            task = _Download(uuid4().hex, url, series_id, episode)
            self._tasks[task.task_id] = task
            self._worker.submit(self._run, task)
            return task.receipt()

    def get(self, task_id: str) -> dict:
        with self._lock:
            return self._task(task_id).receipt()

    def list(self) -> list[dict]:
        """Recover accepted tasks after a Chat cancellation lost its tool receipt."""
        with self._lock:
            return [task.receipt() for task in self._tasks.values()]

    def _task(self, task_id: str) -> _Download:
        try:
            return self._tasks[task_id]
        except (KeyError, TypeError):
            raise ValueError("下载任务不存在，或应用重启后已不再保留其下载状态。") from None

    def cancel(self, task_id: str) -> dict:
        with self._lock:
            task = self._task(task_id)
            if task.state == "IMPORTING":
                raise ValueError("文件正在提交到素材库，请等待导入完成后控制解析任务。")
            if task.state not in {"IMPORTED", "FAILED", "CANCELLED"}:
                task.cancel.set()
                task.state = "CANCELLING"
            return task.receipt()

    def retry(self, task_id: str) -> dict:
        with self._lock:
            task = self._task(task_id)
            if self._closed:
                raise ValueError("下载服务已关闭。")
            if task.state in {"FAILED", "CANCELLED"}:
                if task.error and task.error.get("retryable") is False:
                    raise DownloadFailure(task.error["code"], task.error["message"], retryable=False)
                self._validate_series(task.series_id)
                task.cancel = Event()
                task.state, task.error, task.progress = "QUEUED", None, 0.
                self._worker.submit(self._run, task)
            return task.receipt()

    def close(self):
        with self._lock:
            self._closed = True
            for task in self._tasks.values():
                if task.state != "IMPORTING":
                    task.cancel.set()
        self._worker.shutdown(wait=True)
        shutil.rmtree(self._root, ignore_errors=True)

    def _run(self, task: _Download):
        directory = self._root / task.task_id
        deadline = monotonic() + self._timeout

        def check():
            if task.cancel.is_set():
                raise InterruptedError
            if monotonic() >= deadline:
                raise DownloadFailure("DOWNLOAD_TIMEOUT", "下载超时，可以稍后重试。")

        def progress(value):
            check()
            if isinstance(value, (int, float)) and math.isfinite(value):
                with self._lock:
                    task.progress = min(1., max(0., value))

        try:
            check()
            with self._lock:
                task.state = "DOWNLOADING"
            if task.downloaded is None:
                directory.mkdir(mode=0o700, exist_ok=True)
                media = self._download(task.source_url, directory, check, progress, self._maximum_bytes)
                check()
                path = media.path.resolve(strict=True)
                if directory.resolve() not in path.parents or media.path.is_symlink():
                    raise DownloadFailure("INVALID_DOWNLOAD", "下载文件不属于当前任务。")
                if not path.is_file() or not 0 < path.stat().st_size <= self._maximum_bytes:
                    raise DownloadFailure("DOWNLOAD_SIZE_LIMIT", "下载文件为空或超过大小限制。")
                task.downloaded = media
            media = task.downloaded
            with self._lock:
                check()
                task.title, task.duration_ms, task.progress = media.title, media.duration_ms, 1.
                task.state = "IMPORTING"
            self._validate_series(task.series_id)
            receipt = self._import(media.path, task.series_id, task.episode,
                                   idempotency_key="chat-download:" + task.task_id)
            # Import is the commit boundary. Cancellation cannot turn an already
            # committed video into a cancelled download or trigger a second import.
            video_id = receipt.get("video_id") or receipt.get("videoID")
            parse_id = receipt.get("parse_task_id") or receipt.get("videoParseTaskID")
            if not isinstance(video_id, str) or not video_id or not isinstance(parse_id, str) or not parse_id:
                raise DownloadFailure("INVALID_IMPORT_RECEIPT", "导入未返回完整的视频和解析任务标识。")
            with self._lock:
                task.video_id, task.parse_task_id, task.state = video_id, parse_id, "IMPORTED"
            shutil.rmtree(directory, ignore_errors=True)
        except InterruptedError:
            with self._lock:
                task.state = "CANCELLED"
        except Exception as exc:
            with self._lock:
                if isinstance(exc, DownloadFailure):
                    code, message = exc.code, str(exc)
                elif task.state == "IMPORTING":
                    code, message = "IMPORT_FAILED", "视频已下载，但导入未完成。请检查素材库和解析配置后重试。"
                else:
                    code, message = "DOWNLOAD_FAILED", "视频下载失败，请检查链接和网络后重试。"
                task.error = {"code": code, "message": message,
                              "retryable": exc.retryable if isinstance(exc, DownloadFailure) else True}
                task.state = "CANCELLED" if task.cancel.is_set() else "FAILED"
        finally:
            if task.downloaded is None:
                shutil.rmtree(directory, ignore_errors=True)


class _QuietLogger:
    def debug(self, *_): pass
    def warning(self, *_): pass
    def error(self, *_): pass


def download_bilibili(url: str, directory: Path, check: Callable[[], None],
                      progress: Callable[[float], None], maximum_bytes: int) -> DownloadedVideo:
    """Use the fixed Bilibili extractor and native HTTP downloads; no shell/FFmpeg."""
    from yt_dlp import YoutubeDL

    url = bilibili_video_url(url)
    transferred: dict[str, int] = {}

    def update(status):
        check()
        downloaded = status.get("downloaded_bytes") or 0
        total = status.get("total_bytes") or status.get("total_bytes_estimate") or 0
        transferred[str(status.get("filename"))] = downloaded
        if total > maximum_bytes or sum(transferred.values()) > maximum_bytes:
            raise DownloadFailure("DOWNLOAD_SIZE_LIMIT", "视频超过单次下载大小限制。")
        if total:
            progress(downloaded / total)

    options = {
        "quiet": True, "no_warnings": True, "logger": _QuietLogger(), "cachedir": False,
        "noplaylist": True, "socket_timeout": 15, "retries": 1, "fragment_retries": 1,
        "progress_hooks": [update], "fixup": "never", "postprocessors": [],
        "format": "bestvideo[protocol=https][height<=720]+bestaudio[protocol=https]/best[protocol=https][height<=720]",
        "max_filesize": maximum_bytes, "overwrites": True, "js_runtimes": {},
    }
    check()
    try:
        with YoutubeDL(options) as downloader:
            info = downloader.extract_info(url, download=False, ie_key="BiliBili")
            check()
            if not info or info.get("_type", "video") != "video" or info.get("is_live"):
                raise DownloadFailure("UNSUPPORTED_VIDEO", "当前链接不是可下载的 Bilibili 单视频。")
            formats = info.get("requested_formats") or [info]
            if not 1 <= len(formats) <= 2:
                raise DownloadFailure("UNSUPPORTED_FORMAT", "平台未提供可用的单视频格式。")
            if sum(fmt.get("filesize") or fmt.get("filesize_approx") or 0 for fmt in formats) > maximum_bytes:
                raise DownloadFailure("DOWNLOAD_SIZE_LIMIT", "视频超过单次下载大小限制。")
            sources = []
            for index, fmt in enumerate(formats):
                check()
                source_url = urlsplit(fmt.get("url", ""))
                host = source_url.hostname or ""
                if (fmt.get("protocol") != "https" or source_url.scheme != "https"
                        or source_url.username or source_url.password or source_url.port not in {None, 443}
                        or not any(host == domain or host.endswith("." + domain) for domain in ("bilivideo.com", "bilivideo.cn", "bilibili.com", "hdslb.com"))):
                    raise DownloadFailure("UNSUPPORTED_FORMAT", "平台返回了不支持的媒体来源。")
                path = directory / f"stream-{index}.media"
                details = {**info, **fmt}
                details.pop("requested_formats", None)
                success, _ = downloader.dl(str(path), details)
                if not success or not path.is_file():
                    raise DownloadFailure("DOWNLOAD_FAILED", "视频流下载未完成。")
                sources.append(path)
            output = directory / "video.mp4"
            remux_video(sources, output, check, maximum_bytes)
            check()
            from engine.common.pyav_media import PyAVMedia
            duration = PyAVMedia().probe_duration(output, check_active=check)
            return DownloadedVideo(output, str(info.get("title") or info.get("id") or "Bilibili 视频")[:200], duration)
    except (DownloadFailure, InterruptedError):
        raise
    except Exception as exc:
        check()
        message = str(exc).lower()
        if any(marker in message for marker in ("login", "sign in", "cookies", "premium", "members-only")):
            raise DownloadFailure("SOURCE_AUTH_REQUIRED", "平台要求登录或会员授权；当前仅支持无需登录的公开视频。") from None
        if "412" in message or "403" in message:
            raise DownloadFailure("SOURCE_REQUEST_REJECTED", "平台拒绝了下载请求，请稍后重试。") from None
        raise DownloadFailure("DOWNLOAD_FAILED", "视频下载失败，请检查链接和网络后重试。") from None


def remux_video(sources: list[Path], output: Path, check: Callable[[], None], maximum_bytes: int):
    """Copy video/audio packets into MP4 in timestamp order using bundled libav."""
    import av

    with ExitStack() as cleanup:
        inputs = [cleanup.enter_context(av.open(str(path))) for path in sources]
        destination = cleanup.enter_context(av.open(str(output), mode="w", format="mp4"))
        streams = []
        kinds = set()
        for container in inputs:
            for stream in container.streams:
                if stream.type not in {"audio", "video"} or stream.type in kinds:
                    continue
                kinds.add(stream.type)
                target = destination.add_stream_from_template(stream)
                streams.append((container, stream, target))
        if "video" not in kinds:
            raise DownloadFailure("INVALID_VIDEO", "下载内容没有视频轨道。")

        def packets(container, stream, target):
            for packet in container.demux(stream):
                check()
                if packet.dts is not None:
                    stamp = Fraction(packet.dts) * packet.time_base
                    packet.stream = target
                    yield stamp, packet

        # Streams in a combined input share a container cursor. One iterator per
        # container is required; reopen a source for each selected stream.
        iterators = []
        for container, stream, target in streams:
            isolated = cleanup.enter_context(av.open(container.name))
            iterators.append(packets(isolated, isolated.streams[stream.index], target))
        queue = []
        for index, iterator in enumerate(iterators):
            first = next(iterator, None)
            if first is not None:
                heapq.heappush(queue, (first[0], index, first[1]))
        while queue:
            _, index, packet = heapq.heappop(queue)
            check()
            destination.mux(packet)
            if output.exists() and output.stat().st_size > maximum_bytes:
                raise DownloadFailure("DOWNLOAD_SIZE_LIMIT", "视频超过单次下载大小限制。")
            following = next(iterators[index], None)
            if following is not None:
                heapq.heappush(queue, (following[0], index, following[1]))
    if not 0 < output.stat().st_size <= maximum_bytes:
        raise DownloadFailure("DOWNLOAD_SIZE_LIMIT", "下载文件为空或超过大小限制。")
