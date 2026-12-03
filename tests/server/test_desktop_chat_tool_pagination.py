"""Local Chat catalogs fit the actual serialized tool budget without skipping rows."""
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.chat.common.state import ExecutionControl
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID
from server.desktop.chat_tools import DesktopChatTools


@pytest.fixture
def catalog(tmp_path):
    executions = []

    def create(kind, *, count=124, budget=16384, selected=True, long_titles=True):
        rows = []
        selected_series = set()
        visible_ids = []
        for index in range(count):
            series_id = f"series-{index}" if kind == "series" else f"series-{index % 3}"
            visible = not selected or index % 3 == 0
            if visible:
                selected_series.add(series_id)
                visible_ids.append(f"row-{index}")
            title = (("汉字🎬" * 63 if long_titles else "记录") if visible else "SECRET-OUTSIDE-SCOPE") + str(index)
            if kind == "series":
                rows.append(SimpleNamespace(series_id=series_id, display_name=title, name=title,
                                            video_count=1, ready_video_count=0))
                if visible:
                    visible_ids[-1] = series_id
            elif kind == "tasks":
                task = SimpleNamespace(video_parse_task_id=f"row-{index}", video_id=f"video-{index}",
                                       detail={}, status="COMPLETE", processing_duration_ms=2000,
                                       last_error=None, version=1, lease_version=0)
                rows.append(SimpleNamespace(task=task, series_name=title, original_filename=title,
                    episode_order=index + 1, is_latest=True, has_active_execution_lease=False,
                    has_active_prefix_lease=False, has_active_prefix_suffix_lease=False,
                    upload_session_id=f"upload-{index}", pending_takeover_enabled=True))
            else:
                rows.append({"task_id": f"row-{index}", "series_id": series_id, "title": title,
                             "source_url": "https://www.bilibili.com/video/BV1nx411u79K",
                             "state": "IMPORTED", "progress": 1.0, "video_id": f"video-{index}",
                             "parse_task_id": f"parse-{index}", "error": None, "persistent": False})

        library = Mock()
        library.list_series.side_effect = lambda *, offset, limit: rows[offset:offset + limit]
        library.list_tasks.side_effect = lambda *, offset, limit: rows[offset:offset + limit]
        library.video.side_effect = lambda video_id: SimpleNamespace(series_id=f"series-{int(video_id.split('-')[1]) % 3}")
        app = SimpleNamespace(_root=tmp_path / str(len(executions)), library=library,
                              profile=SimpleNamespace(config=SimpleNamespace(agent_runtime={"max_tool_result_bytes": budget})))
        execution = DesktopChatTools(app)
        executions.append(execution)
        execution.downloads.list = lambda: rows
        inputs = {"tenant_id": DEFAULT_LOCAL_TENANT_ID, "series_ids": list(selected_series),
                  "extra_context": {"library_scope": "selected" if selected else "all"}}
        names = {"series": "list_series", "tasks": "list_parse_tasks", "downloads": "list_downloads"}
        tool = next(tool for tool in execution(inputs, ExecutionControl(None)) if tool.name == names[kind])
        return tool, rows, visible_ids

    yield create
    for execution in executions:
        execution.close()


@pytest.mark.parametrize("kind", ["series", "tasks", "downloads"])
@pytest.mark.parametrize("budget", [16384, 4096])
@pytest.mark.parametrize("selected", [False, True])
def test_long_utf8_catalog_pages_keep_all_visible_rows(catalog, kind, budget, selected):
    tool, rows, expected = catalog(kind, budget=budget, selected=selected)
    key = {"series": "series_id", "tasks": "id", "downloads": "task_id"}[kind]
    offset, received, page_count = 0, [], 0
    while True:
        content = tool.invoke({"offset": offset})
        assert len(content.encode("utf-8")) <= budget
        assert "SECRET-OUTSIDE-SCOPE" not in content
        page = json.loads(content)
        assert "error" not in page, page
        assert 0 < len(page[kind]) <= 50
        received.extend(row[key] for row in page[kind])
        for row in page[kind]:
            assert "汉字🎬" * 63 in row[{"series": "name", "tasks": "title", "downloads": "title"}[kind]]
        page_count += 1
        assert page_count <= len(rows)
        if page["next_offset"] is None:
            break
        assert offset < page["next_offset"] <= len(rows)
        offset = page["next_offset"]
    assert received == expected and page_count > 1
    assert json.loads(tool.invoke({"offset": len(rows) + 1})) == {kind: [], "next_offset": None}


@pytest.mark.parametrize("kind", ["series", "tasks", "downloads"])
@pytest.mark.parametrize("count", [0, 50, 51])
def test_catalog_next_offset_at_count_boundary(catalog, kind, count):
    tool, _rows, expected = catalog(kind, count=count, selected=False, long_titles=False, budget=65536)
    first = json.loads(tool.invoke({}))
    assert len(first[kind]) == min(count, 50)
    assert first["next_offset"] == (50 if count > 50 else None)
    if count > 50:
        second = json.loads(tool.invoke({"offset": first["next_offset"]}))
        key = {"series": "series_id", "tasks": "id", "downloads": "task_id"}[kind]
        assert [row[key] for row in second[kind]] == expected[50:]
        assert second["next_offset"] is None


def test_scope_filter_scans_past_empty_source_pages(catalog):
    tool, rows, _expected = catalog("series", count=120, selected=True, long_titles=False)
    for row in rows:
        row.series_id = "hidden"
    rows[110].series_id = "series-0"
    result = json.loads(tool.invoke({}))
    assert [row["series_id"] for row in result["series"]] == ["series-0"]
    assert result["next_offset"] is None


def test_one_oversized_row_is_reported_without_silently_skipping_it(catalog):
    tool, _rows, _expected = catalog("tasks", count=1, selected=False, budget=512)
    content = tool.invoke({})
    assert len(content.encode("utf-8")) <= 512
    result = json.loads(content)
    assert result["error"]["code"] == "OPERATION_REJECTED"
    assert "单条记录" in result["error"]["message"]
