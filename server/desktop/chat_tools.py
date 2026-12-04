"""Connect shared tool declarations to the existing native library operations."""
from threading import Event, Lock
from dataclasses import asdict
from time import monotonic

from agent.utils.errors import AgentToolOutputError
from agent.utils.tool_output import bounded_json
from server.config.agent import AgentServiceConfig
from server.config.chat_tools import load_chat_tools
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID
from server.repository.library import SeriesConflictError
from server.repository.upload import UploadConflictError, UploadStateError
from server.service.chat_tools import ChatTools, ToolContext
from server.service.chat_video_tools import register_video_tools, register_library_source_tools
from server.service.chat_opencli_tools import register_opencli_tools
from server.service.opencli import OpenCLI
from server.service.video_parse_errors import VideoParseConflictError


class DesktopChatTools:
    def __init__(self, application):
        self.application = application
        self.config = load_chat_tools("desktop")
        self._maximum_result_bytes = AgentServiceConfig(
            **application.profile.config.agent_runtime,
        ).max_tool_result_bytes
        self._lock = Lock()
        self._destinations = {}
        self.downloads = None
        if self.config.execution_backend == "local" and "video_ingestion" in self.config.enabled_features:
            from server.service.video_download import VideoDownloads
            self.downloads = VideoDownloads(
                application._root.resolve() / "media" / "work" / "chat-downloads",
                self._import, lambda series_id: application.library.series(series_id),
            )
        self.opencli = None
        if self.config.execution_backend == "local" and "platform_research" in self.config.enabled_features:
            self.opencli = OpenCLI(self.config.opencli, maximum_result_bytes=self._maximum_result_bytes)
        self.registry = ChatTools(self.config, {
            "video_library": self, **({"video_downloads": self} if self.downloads is not None else {}),
            **({"opencli": self.opencli} if self.opencli is not None else {}),
        })
        register_video_tools(self.registry)
        register_opencli_tools(self.registry)
        register_library_source_tools(self.registry)

    def close(self):
        if self.downloads is not None:
            self.downloads.close()

    def __call__(self, inputs, control, *, include_library_sources=False):
        if inputs["tenant_id"] != DEFAULT_LOCAL_TENANT_ID:
            raise ValueError("Desktop tools require the local workspace")
        whole_library = (inputs.get("extra_context") or {}).get("library_scope") == "all"
        # The embedded app operates as the existing local owner. These are local
        # operation permissions, not proof of a subscription or paid entitlement.
        permissions = {"library.read", "library.write", "parse.manage"}
        if self.downloads is not None:
            permissions.add("video.import")
        if self.opencli is not None:
            permissions.add("platform.read")
        context = ToolContext(
            tenant_id=inputs["tenant_id"], permissions=frozenset(permissions), control=control,
            series_ids=None if whole_library else frozenset(inputs["series_ids"]),
        )
        tools = self.registry.tools(context, maximum_result_bytes=self._maximum_result_bytes)
        # Supervisor owns retrieval evidence and source-card registration. MCP
        # clients need native source references instead; those references cannot
        # be submitted as Supervisor evidence IDs.
        return tools if include_library_sources else [tool for tool in tools
            if tool.name not in {"search_library", "read_library_source"}]

    def _import(self, path, series_id, episode, *, idempotency_key):
        from .runtime import LocalImportExpiredError
        # A retry after import committed must reuse the exact series and episode.
        with self._lock:
            if idempotency_key not in self._destinations:
                series = self.application.library.series(series_id)
                order = episode or max((item.episode_order for item in (*series.videos, *series.pending_uploads)), default=0) + 1
                self._destinations[idempotency_key] = (series_id, order)
            destination, order = self._destinations[idempotency_key]
            if destination != series_id:
                raise ValueError("下载任务的导入目标已变化。")
            try:
                result = self.application.import_local(
                    {"path": str(path), "seriesID": destination, "episode": order},
                    idempotency_key=idempotency_key,
                )
            except LocalImportExpiredError as error:
                from server.service.video_download import DownloadFailure
                raise DownloadFailure(
                    "IMPORT_EXPIRED", "原导入会话已过期或已取消，不能继续重试。请先核对素材库，重新打开应用后再发起下载。",
                    retryable=False,
                ) from error
        return {"video_id": result["videoID"], "parse_task_id": result["parseTaskID"]}

    def list_series(self, offset, context):
        def project(row):
            if context.series_ids is None or row.series_id in context.series_ids:
                return {"series_id": row.series_id, "name": row.display_name or row.name,
                        "video_count": row.video_count, "ready_count": row.ready_video_count}

        return self._page("series", offset, context,
                          lambda start: self.application.library.list_series(offset=start, limit=50), project)

    def _page(self, key, offset, context, read, project, *, metadata=None):
        # Keep the underlying offsets: filtered records must not shift the next
        # page past an item omitted because of the UTF-8 result budget.
        entries = []
        position = offset
        while len(entries) < 51:
            context.control.check()
            rows = read(position)
            for index, row in enumerate(rows):
                context.control.check()
                item = project(row)
                if item is not None:
                    entries.append((position + index, item))
                    if len(entries) == 51:
                        break
            position += len(rows)
            if len(rows) < 50:
                break
        if not entries:
            return {**(metadata or {}), key: [], "next_offset": None}
        for count in range(min(50, len(entries)), 0, -1):
            payload = {**(metadata or {}), key: [item for _, item in entries[:count]],
                       "next_offset": entries[count][0] if count < len(entries) else None}
            try:
                bounded_json(payload, self._maximum_result_bytes)
            except AgentToolOutputError:
                continue
            return payload
        raise ValueError("单条记录超过当前工具返回大小限制，请在资料库中查看。")

    def create_series(self, name, context):
        if context.series_ids is not None:
            raise ValueError("创建新系列需要在全部资料库范围中操作。")
        try:
            row = self.application.library.create_series(name)
        except SeriesConflictError as error:
            raise ValueError("同名系列已存在，请查询系列列表后选择。") from error
        return {"series_id": row.series_id, "name": row.name}

    def search_library(self, args, context):
        scope = args.series_ids
        if scope is None:
            scope = (list(context.series_ids) if context.series_ids is not None else
                     [row.series_id for row in self.application.library.list_series(limit=51)])
            if len(scope) > 50:
                raise ValueError("请选择要检索的系列，单次最多 32 个。")
        for series_id in scope:
            context.require_series(series_id)
        if not scope:
            return {"hits": [], "partial": False, "next_offset": None, "total_hits": 0}
        result = self.application.library.search(args.query, series_ids=scope,
            keywords_only=args.keywords_only, top_k=args.top_k)
        return self._page("hits", args.offset, context,
            lambda start: result.hits[start:start + 50], asdict,
            metadata={"partial": result.partial, "total_hits": len(result.hits)})

    def read_library_source(self, source_ref, context):
        result = self.application.library.open_result(source_ref)
        context.require_series(result.series_id)
        payload = {**asdict(result), "path": str(result.path)}
        try:
            bounded_json(payload, self._maximum_result_bytes)
        except AgentToolOutputError:
            payload["description"] = ""
            payload["description_omitted"] = True
        return payload

    def download(self, url, series_id, episode, context):
        context.require_series(series_id)
        if self.downloads is None:
            raise ValueError("当前部署未配置下载执行服务。")
        return self.downloads.start(url, series_id, episode)

    def download_status(self, task_id, context, wait_seconds=0):
        if self.downloads is None:
            raise ValueError("当前部署未配置下载执行服务。")
        result = self.downloads.get(task_id)
        context.require_series(result["series_id"])
        return self._wait(lambda: self.downloads.get(task_id), result, context, wait_seconds,
                          lambda row: row["state"] in {"IMPORTED", "FAILED", "CANCELLED"})

    def list_downloads(self, offset, context):
        rows = [row for row in self.downloads.list()
                if context.series_ids is None or row["series_id"] in context.series_ids]
        return self._page("downloads", offset, context, lambda start: rows[start:start + 50], lambda row: row)

    @staticmethod
    def _wait(read, result, context, seconds, finished):
        deadline = monotonic() + seconds
        cancellation = context.control.cancellation or Event()
        while monotonic() < deadline and not finished(result):
            context.control.check()
            cancellation.wait(min(.2, max(0, deadline - monotonic())))
            context.control.check()
            result = read()
        return result

    def control_download(self, task_id, action, context):
        self.download_status(task_id, context)
        return self.downloads.cancel(task_id) if action == "cancel" else self.downloads.retry(task_id)

    def _task(self, task_id, context):
        task = self.application.library.task(task_id)
        context.require_series(self.application.library.video(task.task.video_id).series_id)
        return task

    def list_parse_tasks(self, offset, context):
        from .app import _job_item
        def project(row):
            series = self.application.library.video(row.task.video_id).series_id
            if context.series_ids is None or series in context.series_ids:
                return _job_item(row)

        return self._page("tasks", offset, context,
                          lambda start: self.application.library.list_tasks(offset=start, limit=50), project)

    def parse_status(self, task_id, context, wait_seconds=0):
        self._task(task_id, context)
        read = lambda: self.application.call("taskDetail", {"id": task_id})
        return self._wait(read, read(), context, wait_seconds,
                          lambda row: row["status"] in {"COMPLETE", "PARSING_FAILED", "INDEXING_FAILED"} or row["paused"])

    def control_parse(self, task_id, action, version, lease_version, context):
        detail = self._task(task_id, context)
        task = detail.task
        if task.version != version or task.lease_version != lease_version:
            raise ValueError("任务版本已变化，请重新查询状态后再操作。")
        try:
            if action == "retry":
                if not detail.upload_session_id:
                    raise ValueError("此任务没有可重试的导入记录。")
                self.application.call("retry", {"uploadID": detail.upload_session_id,
                                               "version": version, "leaseVersion": lease_version})
            else:
                self.application.call("pause", {"id": task_id, "paused": action == "pause",
                                               "version": version, "leaseVersion": lease_version})
        except (VideoParseConflictError, UploadConflictError, UploadStateError) as error:
            raise ValueError("任务状态已变化或暂不允许此操作，请重新查询状态。") from error
        return self.parse_status(task_id, context)
