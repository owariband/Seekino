"""Local watch conversations use the same agent records and image store as the Web app."""
from contextvars import ContextVar
from copy import deepcopy
from pathlib import Path
from threading import Lock
from time import time_ns
from uuid import uuid4

from sqlalchemy import select

from server.constants.identity import LOCAL_USER_ID
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID as TENANT
from server.model.agent import AgentConversation, AgentMessage
from server.repository.agent import AgentRepository
from server.service.agent_attachments import AgentAttachmentService


LIBRARY_CHAT = "@library"
watch_updates = ContextVar("watch_updates", default=None)
watch_stages = ContextVar("watch_stages", default=None)
watch_cancellation = ContextVar("watch_cancellation", default=None)


def now_ms():
    return time_ns() // 1_000_000


class WatchHistory:
    def __init__(self, sessions, artifacts, images):
        self.sessions = sessions
        self.repo = AgentRepository(sessions)
        self.images = AgentAttachmentService(self.repo, artifacts, config=images)
        self.artifacts = artifacts
        self.max_bytes = images.maximum_upload_size_bytes
        self._supervisor_sessions = None
        self._sessions_lock = Lock()

    @property
    def supervisor_sessions(self):
        with self._sessions_lock:
            if self._supervisor_sessions is None:
                from gateway.agent_model.deepagents import DeepAgentSessionStore
                self._supervisor_sessions = DeepAgentSessionStore()
            return self._supervisor_sessions

    def close(self):
        if self._supervisor_sessions is not None:
            self._supervisor_sessions.close()

    def recover(self):
        with self.sessions() as session:
            interrupted = session.scalars(select(AgentMessage.id).join(
                AgentConversation, AgentMessage.conversation_id == AgentConversation.id,
            ).where(AgentConversation.idempotency_key.startswith("desktop-watch/"),
                    AgentConversation.tenant_id == TENANT, AgentConversation.owner_id == LOCAL_USER_ID,
                    AgentMessage.status == "PROCESSING")).all()
        for message in interrupted:
            self.fail(message, "上次回答因应用关闭而中断。")

        self.images.reconcile_deletions()

    def threads(self, video):
        with self.sessions() as session:
            rows = session.execute(select(AgentConversation.id, AgentConversation.title).where(
                AgentConversation.idempotency_key.startswith(f"desktop-watch/{video}/", autoescape=True),
                AgentConversation.tenant_id == TENANT, AgentConversation.owner_id == LOCAL_USER_ID,
            ).order_by(AgentConversation.last_message_time.desc(), AgentConversation.id.desc())).all()
        return [{"id": identifier, "title": title} for identifier, title in rows]

    def view(self, video, thread=None):
        threads = self.threads(video)
        if thread is None:
            thread = threads[0]["id"] if threads else ""
        if thread and not any(t["id"] == thread for t in threads):
            raise ValueError("此对话不属于当前视频。")
        rows = self.repo.list_messages(thread, TENANT, after_sequence_no=-1, limit=None) if thread else []
        messages = []
        context = {}
        for row in rows:
            if row.role == "USER":
                context = row.extra_context or {}
            failed = row.status != "COMPLETED"
            attachments = []
            for item in row.attachments:
                try:
                    stored = self.artifacts.read_conversation_attachment(thread, item["mediaUri"])
                    url = self.artifacts.resolve(stored.uri).as_uri()
                except (ValueError, OSError):
                    url = ""
                attachments.append({"mediaUri": item["mediaUri"], "previewUrl": url})
            messages.append({"role": row.role.lower(), "text": row.content or (
                row.last_error.message if row.last_error else "正在回答…"), "positionMs": context.get("positionMs", 0),
                "sourceRef": context.get("sourceRef", ""),
                "sources": self.sources(thread, row) if row.role == "ASSISTANT" and row.search_result is not None else context.get("sources", []),
                "failed": failed, "attachments": attachments})
        return {"threadID": thread, "threads": threads, "messages": messages}

    def create(self, video, title):
        uid = str(uuid4())
        self.repo.create_conversation(conversation_id=uid, tenant_id=TENANT, title=title[:80],
                                      idempotency_key=f"desktop-watch/{video}/{uid}")
        return uid

    def delete(self, video, thread):
        if not thread:
            raise ValueError("请先选择对话。")
        self.view(video, thread)
        self.repo.delete_conversation(thread, TENANT)
        if self._supervisor_sessions is not None:
            self._supervisor_sessions.delete_thread(thread)
        self.images.delete_conversation_artifacts(thread)
        return self.view(video)

    def start(self, video, series, thread, question, position, reference, path, model, *, sources=()):
        if thread:
            self.view(video, thread)
        else:
            thread = self.create(video, question)
        attachments = []
        attachment_path = None
        if path:
            file = Path(path)
            if not file.is_file() or file.stat().st_size > self.max_bytes:
                raise ValueError("参考图片不可读或超过大小限制。")
            with file.open("rb") as stream:
                data = stream.read(self.max_bytes + 1)
            image = self.images.upload(thread, data, tenant_id=TENANT)
            attachments = [{"mediaUri": image.media_uri}]
            attachment_path = self.artifacts.resolve(image.media_uri)
        assistant = str(uuid4())
        self.repo.start_message(conversation_id=thread, tenant_id=TENANT, content=question,
            model_name=model, requested_top_k=1, requested_run_options={}, idempotency_key=str(uuid4()),
            series_ids=series, requested_series_ids=series, user_message_id=str(uuid4()),
            assistant_message_id=assistant, now=now_ms(), attachments=attachments,
            extra_context={"videoID": video, "positionMs": position, "sourceRef": reference, "sources": list(sources)})
        return thread, assistant, attachment_path

    def checkpoint(self, message, text):
        self.repo.checkpoint_assistant_message(message, content=text, now=now_ms())

    def finish(self, message, answer, *, search_result=None, render_blocks=None, resolved_series_ids=None):
        self.repo.complete_assistant_message(message, content=answer, search_result=search_result,
                                            render_blocks=render_blocks, now=now_ms(),
                                            resolved_series_ids=resolved_series_ids)

    def fail(self, message, error):
        self.repo.fail_assistant_message(message, error=error, public_message=error, now=now_ms())

    def history(self, thread, before_sequence_no, *, after_sequence_no=-1, limit=None):
        from server.utils.media import image_uri_to_data_url
        rows = self.repo.list_recent_completed_messages(thread, TENANT,
            before_sequence_no=before_sequence_no, after_sequence_no=after_sequence_no, limit=limit)
        def resolve(uri):
            return self.images.get_content(thread, uri, tenant_id=TENANT).path
        return [{"role": row.role, "content": row.content or "", "messageId": row.message_id,
                 "sequenceNo": row.sequence_no, "status": row.status, "seriesIds": list(row.series_ids),
                 "searchResult": row.search_result,
                 **({"attachments": list(row.attachments), "imageUrls": [
                     image_uri_to_data_url(item["mediaUri"], resolve=resolve) for item in row.attachments
                 ]} if row.role == "USER" and row.attachments else {})} for row in rows]

    def session_context(self, thread, message, cancellation):
        from gateway.agent_model.contracts import SupervisorSessionContext
        pair = self.repo.get_message_pair(thread, TENANT, message_id=message)
        conversation = self.repo.get_conversation(thread, TENANT)
        def save(key, state):
            if cancellation is not None and cancellation.is_set():
                raise InterruptedError("已停止回答。")
            self.repo.save_runtime_session(thread, TENANT, message_id=message, key=key, state=state)
        return SupervisorSessionContext(
            states=deepcopy((conversation.detail or {}).get("runtimeSessions", {})),
            message_sequence_no=pair.assistant_message.sequence_no,
            load_history=lambda after: self.history(thread, pair.user_message.sequence_no, after_sequence_no=after),
            save_state=save,
        )

    def sources(self, thread, row):
        evidence = {item["evidence"]["videoChunkId"]: item["evidence"]
                    for item in (row.search_result or {}).get("hits", [])}
        sources = []
        for index, block in enumerate(row.render_blocks or ()):
            if block.get("type") != "video" or block.get("videoChunkId") not in evidence:
                continue
            item = evidence[block["videoChunkId"]]
            sources.append(dict(sourceRef=f"chat.{thread}.{row.message_id}.{index}",
                videoID=item["videoId"], seriesID=item["seriesId"], title=item["originalFilename"],
                startMs=block["startSeconds"], endMs=block["endSeconds"]))
        return sources

    def resolve_clip(self, reference, persistence):
        from agent.chat.video_search.output import video_range_sources
        from engine.rag.contracts import VideoChunkEvidence
        from server.service.mcp_evidence import StaleEvidenceError, evidence_identity, published_chunk

        try:
            prefix, thread, message, index = reference.split(".")
            if prefix != "chat" or not index.isdigit():
                raise ValueError()
            row = self.repo.get_message_pair(thread, TENANT, message_id=message).assistant_message
            if row.status != "COMPLETED" or not row.search_result:
                raise ValueError()
            block = row.render_blocks[int(index)]
            if block["type"] != "video":
                raise ValueError()
            evidence = {item["evidence"]["videoChunkId"]: item["evidence"] for item in row.search_result["hits"]}
            source_ids = video_range_sources(evidence, block["videoChunkId"], block["startSeconds"], block["endSeconds"],
                                            source_video_chunk_ids=block.get("sourceVideoChunkIds"))
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise ValueError("无效的对话片段引用。") from error
        current = {}
        for identifier in source_ids:
            saved = VideoChunkEvidence.model_validate(evidence[identifier])
            if saved.series_id not in row.series_ids:
                raise ValueError("片段不属于此对话的素材范围。")
            item = published_chunk(persistence, identifier, evidence_identity(saved, TENANT), tenant_id=TENANT)
            if any(getattr(item, key) != getattr(saved, key) for key in (
                "content_hash", "original_source_uri", "start_seconds", "end_seconds", "duration_seconds", "sequence_no",
            )):
                raise StaleEvidenceError("片段来源已变化，请重新检索。")
            current[identifier] = item
        return current[block["videoChunkId"]], block["startSeconds"], block["endSeconds"]
