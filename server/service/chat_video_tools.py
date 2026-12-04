"""Shared video operation declarations; execution services own all business state."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from .chat_tools import ChatTools, ToolSpec


Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ListArguments(Arguments):
    offset: int = Field(default=0, ge=0, le=100000, strict=True)


class CreateSeriesArguments(Arguments):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class DownloadArguments(Arguments):
    url: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2048)]
    series_id: Identifier
    episode: int | None = Field(default=None, gt=0, le=2147483647, strict=True)


class TaskArguments(Arguments):
    task_id: Identifier


class LibrarySearchArguments(ListArguments):
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
    series_ids: list[Identifier] | None = Field(default=None, min_length=1, max_length=32)
    keywords_only: bool = False
    top_k: int = Field(default=5, ge=1, le=20, strict=True)


class LibrarySourceArguments(Arguments):
    source_ref: Annotated[str, StringConstraints(min_length=1, max_length=8192)]


class StatusArguments(TaskArguments):
    wait_seconds: int = Field(default=0, ge=0, le=10, strict=True)


class DownloadControlArguments(TaskArguments):
    action: Literal["cancel", "retry"]


class ParseControlArguments(TaskArguments):
    action: Literal["pause", "resume", "retry"]
    version: int = Field(ge=0, strict=True)
    lease_version: int = Field(ge=0, strict=True)


def register_video_tools(tools: ChatTools) -> None:
    definitions = [
        ("list_series", "List actual library series and IDs before choosing an import destination. Returns at most 50 rows; use next_offset to continue.",
         "video_ingestion", "library.read", ListArguments,
         lambda service, args, context: service.list_series(args.offset, context)),
        ("create_series", "Create a named destination series when the user wants a new collection. Available only for the whole local library scope.",
         "video_ingestion", "library.write", CreateSeriesArguments,
         lambda service, args, context: service.create_series(args.name, context)),
        ("download_video", "Download ONE public Bilibili video URL to the selected series, then automatically import and enqueue parsing. Research sources with available platform tools or search_web before selecting a URL. Returns a download task ID immediately; get_download_status tracks the separate download/import stages. Never claim parsing completed from a download receipt.",
         "video_ingestion", "video.import", DownloadArguments,
         lambda service, args, context: service.download(args.url, args.series_id, args.episode, context)),
        ("get_download_status", "Read the actual download/import status and resulting video_id/parse_task_id. Use wait_seconds=10 for bounded monitoring instead of rapid polling. Tasks are scoped to this application run; use parse status after import. After parsing/indexing completes, search the imported evidence within the authorized library scope.",
         "video_ingestion", "library.read", StatusArguments,
         lambda service, args, context: service.download_status(args.task_id, context, args.wait_seconds)),
        ("list_downloads", "Recover download/import task IDs after an interrupted Chat response. Lists this application's accepted tasks, separate from persistent parse tasks.",
         "video_ingestion", "library.read", ListArguments,
         lambda service, args, context: service.list_downloads(args.offset, context)),
        ("control_download", "Cancel a pending/running download or retry a failed download/import. A completed import is not repeated. Cancelling a Chat response does not cancel an accepted download task.",
         "video_ingestion", "video.import", DownloadControlArguments,
         lambda service, args, context: service.control_download(args.task_id, args.action, context)),
        ("list_parse_tasks", "List real parse tasks, current phases and progress. Downloaded is not parsed; COMPLETE and index readiness are separate facts. Returns at most 50 rows.",
         "parse_management", "library.read", ListArguments,
         lambda service, args, context: service.list_parse_tasks(args.offset, context)),
        ("get_parse_status", "Read a parse task's current status, error, version, leaseVersion and available controls. Use wait_seconds=10 for bounded monitoring instead of rapid polling. Query before controlling a task; do not invent task IDs or versions.",
         "parse_management", "library.read", StatusArguments,
         lambda service, args, context: service.parse_status(args.task_id, context, args.wait_seconds)),
        ("control_parse", "Pause/resume/retry an existing parse task with the version and leaseVersion just read from get_parse_status. On conflict read status again; never blindly repeat a control. After parsing/indexing completes, verify the source evidence with library retrieval.",
         "parse_management", "parse.manage", ParseControlArguments,
         lambda service, args, context: service.control_parse(args.task_id, args.action, args.version, args.lease_version, context)),
    ]
    for name, description, feature, permission, schema, handler in definitions:
        service = "video_downloads" if name in {"download_video", "get_download_status", "control_download", "list_downloads"} else "video_library"
        tools.register(ToolSpec(name=name, description=description, service=service,
                                feature=feature, permission=permission, args_schema=schema, handler=handler))


def register_library_source_tools(tools: ChatTools) -> None:
    """Native clients share the same source checks as the library's search UI."""
    tools.register(ToolSpec(name="search_library", service="video_library", feature="video_ingestion",
        permission="library.read", args_schema=LibrarySearchArguments,
        description="Search parsed and indexed local videos. top_k limits candidate chunks; a chunk may match several events. Results are byte-bounded pages; repeat the same query with next_offset to continue. Use returned source_ref with read_library_source to verify the original file and millisecond range. Results are candidates, not proof of unrecorded details. Select series_ids for a large library.",
        handler=lambda service, args, context: service.search_library(args, context)))
    tools.register(ToolSpec(name="read_library_source", service="video_library", feature="video_ingestion",
        permission="library.read", args_schema=LibrarySourceArguments,
        description="Resolve a source_ref from search_library against the current parse version. Returns a local original-video path and [start_ms,end_ms) range; use these to view or extract the actual source. Never invent paths or references.",
        handler=lambda service, args, context: service.read_library_source(args.source_ref, context)))
