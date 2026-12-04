"""Adapt native model connections and presentation to the shared Chat runtime."""
from contextlib import ExitStack, contextmanager

from gateway.model_factory import GatewayClient
from gateway.web_search import WebSearcher


@contextmanager
def open_chat_runtime(library, connection, *, tool_provider=None):
    from server.service.chat_runtime import build_configured_chat_runtime

    config, environ = connection
    # Inherited vision settings may include a parse-only fallback without image
    # or Agent tool support. Native Chat uses the selected connection itself.
    binding = config.resolve_model_binding("vision", environ=environ).model_copy(
        update={"stream": True, "fallback": None},
    )
    sessions = library.watch_history.supervisor_sessions
    with ExitStack() as resources:
        gateway = GatewayClient(config, environ=environ, supervisor_sessions=sessions,
                                allow_local_endpoints=True)
        resources.callback(gateway.close)
        runtime, limits = build_configured_chat_runtime(
            video=library._video, artifacts=library._artifacts, gateway_config=config,
            binding=binding, model_factory=gateway.create_agent_factory(binding),
            web_searcher=WebSearcher(config.web_search, environ=environ),
            frame_extractor=_native_frames, tool_provider=tool_provider,
        )
        resources.callback(runtime.close)
        yield runtime, limits


def _native_frames(source, timestamps, *, output_dir, max_height, timeout_seconds):
    from .watch import _playback_frame
    frames = []
    for index, timestamp in enumerate(timestamps):
        directory = output_dir / str(index)
        directory.mkdir(parents=True, exist_ok=True)
        frames.extend(_playback_frame(source, [timestamp], output_dir=directory,
            max_height=max_height, timeout_seconds=timeout_seconds))
    return frames
