"""Translate native Chat turns to the shared Supervisor and persist its result."""
from contextlib import suppress
from time import monotonic

from agent.chat.common.state import RunInputs
from gateway.media import encode_media_file
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID as TENANT

from .chat import open_chat_runtime
from .watch import _provider_message
from .watch_history import LIBRARY_CHAT, watch_cancellation, watch_stages, watch_updates
from .watch_settings import watch_connection


def _whole_library_scope(library):
    result = []
    while True:
        page = library.list_series(offset=len(result), limit=100)
        result.extend(item.series_id for item in page)
        if len(page) < 100:
            return result


def _series_context(series):
    return [{"seriesId": item.series_id, "name": item.name,
        "displayName": item.display_name or item.name, "description": item.description,
        "transcriptLanguageHint": item.transcript_language_hint,
        "importantExtraData": item.important_extra_data, "characterBible": item.character_bible,
        "videos": [{"episodeOrder": video.episode_order, "title": video.chat_title,
                    "parseStatus": video.parse_status, "hasOutline": video.has_outline}
                   for video in item.videos]} for item in series]


def answer_turn(application, action, args):
    library = application.library
    connection = watch_connection(application._root, application.profile, application.keys)
    if connection is None:
        raise ValueError("请先配置 Kino 问答使用的模型。")
    question = args["question"]
    if not isinstance(question, str) or not question.strip() or len(question) > 4000:
        raise ValueError("请输入 1 至 4000 字的问题。")
    in_library = action == "askLibrary"
    owner = LIBRARY_CHAT if in_library else args["videoID"]
    reference = args.get("sourceRef", "")
    store = library.watch_history
    thread = args.get("threadID", "")
    if thread:
        store.view(owner, thread)
    requested = args.get("seriesIDs", []) if in_library else [args["seriesID"]]
    if not isinstance(requested, list) or any(not isinstance(item, str) for item in requested):
        raise ValueError("系列范围格式有误。")
    scope = list(dict.fromkeys(requested))
    if in_library and not scope:
        scope = _whole_library_scope(library)
    series = [library.series(identifier) for identifier in scope]
    series_context = _series_context(series)
    position = 0
    current_video = None
    extra_context = {"library_scope": "all" if in_library and not requested else "selected"}
    source_views = []
    if not in_library:
        original = library.open_video(owner)
        position = args["positionMs"]
        if (original.series_id != args["seriesID"] or type(position) is not int
                or not 0 <= position <= original.duration_ms or original.duration_ms <= 0):
            raise ValueError("提问的系列或播放位置无效。")
        position = min(position, original.duration_ms - 1)
        video = library.video(owner)
        current_video = {"videoId": owner, "seriesId": video.series_id, "series": series[0].name,
            "seriesDisplayName": series[0].display_name or series[0].name,
            "episode": video.episode_order, "title": video.chat_title, "positionSeconds": position}
        extra_context["playback"] = {"videoId": owner, "seriesId": video.series_id,
            "episodeOrder": video.episode_order, "positionSeconds": position}
        if reference:
            clip = library.open_result(reference)
            if clip.video_id != owner or clip.series_id != video.series_id:
                raise ValueError("引用的片段不属于当前视频。")
            source_views.append(dict(sourceRef=reference, videoID=owner, seriesID=video.series_id,
                title=video.chat_title, startMs=clip.start_ms, endMs=clip.end_ms))
    binding = connection[0].resolve_model_binding("vision", environ=connection[1])
    thread, message, attachment = store.start(owner, scope, thread, question, position,
        reference, args.get("attachmentPath"), binding.model, sources=source_views)
    pair = store.repo.get_message_pair(thread, TENANT, message_id=message)
    cancellation = watch_cancellation.get()
    partial = ""
    last_checkpoint = None
    publish, publish_stage = watch_updates.get(), watch_stages.get()

    def emit(event):
        nonlocal partial, last_checkpoint
        if event["type"] == "answer.progress":
            if publish_stage:
                publish_stage(str(event["phase"]))
        elif event["type"] in {"answer.snapshot", "answer.delta"}:
            partial = event.get("content", "")
            if publish is not None:
                publish(partial)
            now = monotonic()
            if last_checkpoint is None or now - last_checkpoint >= .35:
                store.checkpoint(message, partial)
                last_checkpoint = now

    runtime = None
    committed = False
    try:
        with open_chat_runtime(library, connection, tool_provider=getattr(application, "chat_tools", None)) as (runtime, limits):
            inputs = RunInputs(
                conversation_id=thread, assistant_message_id=message, tenant_id=TENANT,
                series_ids=scope, series_context=series_context, current_video=current_video,
                user_message=question.strip(), requested_top_k=limits.default_top_k,
                history=store.history(thread, pair.user_message.sequence_no, limit=limits.history_message_limit),
                attachments=list(pair.user_message.attachments),
                image_urls=[encode_media_file(attachment, expected_kind="image")[0]] if attachment else [],
                extra_context=extra_context,
            )
            if publish_stage:
                publish_stage("RETRIEVING")
            def load_context():
                return _series_context([library.series(identifier) for identifier in (
                    _whole_library_scope(library) if in_library and not requested else scope)])

            final = runtime.kick(inputs, load_video_context=load_context,
                **({"resolve_video_scope": lambda: _whole_library_scope(library)} if in_library and not requested else {}),
                session_context=store.session_context(thread, message, cancellation), emit=emit,
                cancellation=cancellation, max_model_calls_per_turn=limits.max_model_calls_per_turn,
                max_tool_calls_per_turn=limits.max_tool_calls_per_turn, max_loop_turns=limits.max_loop_turns)
            if cancellation is not None and cancellation.is_set():
                raise InterruptedError("已停止回答。")
            search_result = final.video_result.model_dump(mode="json", by_alias=True) if final.video_result is not None else None
            blocks = list(final.render_blocks) if final.render_blocks is not None else None
            if search_result is not None:
                legacy_blocks = search_result.pop("renderBlocks", None)
                if blocks is None:
                    blocks = legacy_blocks
            store.finish(message, final.content, search_result=search_result, render_blocks=blocks,
                resolved_series_ids=_whole_library_scope(library) if in_library and not requested else None)
            committed = True
            try:
                runtime.confirm_turn(thread, message, final.content)
            except Exception:
                # The committed SQLite answer owns completion. Reload it on the next turn.
                with suppress(Exception):
                    runtime.delete_thread(thread)
            answer = {"text": final.content, "positionMs": position}
    except Exception as exc:
        if runtime is not None and not committed:
            with suppress(Exception):
                runtime.discard_turn(thread, message)
        if committed:
            raise
        error = "已停止回答。" if cancellation is not None and cancellation.is_set() else _provider_message(exc)
        if partial:
            store.checkpoint(message, partial)
        store.fail(message, error)
        if "threadID" in args:
            return {"watchFailure": error, "watch": store.view(owner, thread)}
        raise RuntimeError(error) from exc
    return {**answer, "watch": store.view(owner, thread)} if "threadID" in args else answer
