"""Check the shipped source tree can import the common Chat without cloud services."""
import subprocess
import sys

from deploy.desktop import build_host


def test_packaged_chat_includes_runtime_and_tool_configuration(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    for package in ("agent", "engine", "gateway", "server", "deploy"):
        (source / package).symlink_to(build_host.ROOT / package, target_is_directory=True)
    config = source / "config"
    config.mkdir()
    (config / "model-pricing.yaml").write_bytes((build_host.ROOT / "config/model-pricing.yaml").read_bytes())
    tool_config = (build_host.ROOT / "config/chat-tools.yaml").read_text()
    (config / "chat-tools.yaml").write_text(tool_config, encoding="utf-8")
    monkeypatch.setattr(build_host, "ROOT", source)
    resources = tmp_path / "Resources"
    resources.mkdir()
    build_host.copy_business_files(resources)
    assert (resources / "config/chat-tools.yaml").read_text() == tool_config
    assert not (resources / "server/bootstrap.py").exists()
    assert not (resources / "gateway/codex").exists()

    script = """
import importlib.abc
from pathlib import Path
import sys

resources = Path(sys.argv[1])
sys.path.insert(0, str(resources))
blocked = ('pymysql', 'elasticsearch', 'redis', 'gateway.codex',
           'gateway.claude_code', 'claude_agent_sdk', 'codex_sdk')

class RejectCloudImports(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if any(fullname == name or fullname.startswith(name + '.') for name in blocked):
            raise AssertionError('packaged Chat imported ' + fullname)

sys.meta_path.insert(0, RejectCloudImports())
import agent.chat.supervisor
import gateway.agent_model.factory
import server.service.chat_runtime
import server.desktop.chat
import server.desktop.mcp
import server.api.chat_mcp
from server.config.chat_tools import load_chat_tools
assert load_chat_tools('desktop').execution_backend == 'local'
assert load_chat_tools('server').execution_backend == 'disabled'
for module in (agent.chat.supervisor, gateway.agent_model.factory, server.service.chat_runtime, server.api.chat_mcp):
    assert Path(module.__file__).is_relative_to(resources), module.__file__
"""
    result = subprocess.run([sys.executable, "-I", "-B", "-c", script, str(resources)],
                            cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
