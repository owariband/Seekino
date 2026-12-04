"""Platform evidence policy, upstream contracts and bounded native execution."""
from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Event, Timer
from time import monotonic

import pytest
from pydantic import ValidationError

from agent.chat.common.errors import AgentModelInvocationError
from agent.chat.common.state import ExecutionControl
from agent.utils.errors import AgentToolFeedbackError
from agent.utils.tool_result import JsonToolResult
from server.config.chat_tools import ChatToolsConfig, OpenCLIConfig, load_chat_tools
from server.service.chat_opencli_tools import register_opencli_tools
from server.service.chat_tools import ChatTools, ToolContext
from server.service.opencli import OpenCLI, OpenCLIFailure
from server.utils.process import run_local_command


@pytest.fixture
def platform(tmp_path):
    # A real child process supplies the installed CLI protocol. No browser or
    # platform request is mocked as a successful live acceptance result.
    executable = tmp_path / "cli.py"
    executable.write_text('''
import json, sys
args = sys.argv[1:]
if args[0] == 'list':
    value = {'commands': [{'command':'bilibili '+name,'access':access} for name,access in
        [('search','read'),('video','read'),('download','read'),('comment','write')]], 'nextOffset':20}
elif args[0] == 'skills':
    value = {'content':'Upstream opencli-usage Skill: discover commands before using them.'}
elif '--help' in args:
    print(json.dumps({'site':args[0],'name':args[1], 'access':'write' if args[1]=='comment' else 'read',
        'positionals':[{'name':'query','type':'str','required':True}],
        'command_options':[{'name':'limit','type':'int'},{'name':'top','type':'bool','default':False}]}))
    sys.exit()
elif args[2] == 'login':
    print(json.dumps({'ok':False,'error':{'code':'AUTH_REQUIRED','message':'Please log in','hint':'Open browser'}}))
    sys.exit(1)
elif args[2] == 'broken':
    print('invalid upstream output'); sys.exit(1)
elif args[2] == 'empty':
    value = []
else:
    value = [{'title':'Python', 'url':'https://www.bilibili.com/video/BVtest',
        'content':'内容'*15000 if args[2]=='large' else args[2], 'argv':args}]
print(json.dumps({'ok':True,'data':value},ensure_ascii=False))
''')
    settings = OpenCLIConfig(command=(sys.executable, str(executable)),
                             sites={"bilibili": {"search", "video", "comment"}})
    service = OpenCLI(settings, maximum_result_bytes=4096)
    registry = ChatTools(ChatToolsConfig(enabled_features={"platform_research"}), {"opencli": service})
    register_opencli_tools(registry)
    context = ToolContext(tenant_id="test", permissions=frozenset({"platform.read"}), control=ExecutionControl(None))
    return registry, context, service


def run(registry, context, query, **values):
    return registry.invoke("opencli_run", {"site": "bilibili", "command": "search",
                                            "arguments": {"query": query, **values}}, context)


def test_discovery_supplies_actual_skill_and_filters_host_and_upstream_policy(platform):
    registry, context, _ = platform
    result = registry.invoke("opencli_discover", {}, context)
    assert result.success
    assert {item['command'] for item in result.payload['commands']} == {"bilibili search", "bilibili video"}
    assert result.payload['next_offset'] == 20
    assert "Upstream opencli-usage" in result.payload['upstream_skill']
    assert "不要求用户枚举比较维度" in result.payload['guidance']
    assert 'upstream_skill' not in registry.invoke("opencli_discover", {"offset": 20}, context).payload


@pytest.mark.parametrize("site,command,arguments", [
    ("bilibili", "download", {"query": "anything"}),  # Upstream says read; host still refuses.
    ("bilibili", "comment", {"query": "anything"}),   # Host entry alone cannot authorize a write.
    ("other", "search", {"query": "anything"}),
    ("bilibili", "search", {"query": "--help"}),
    ("bilibili", "search", {"query": "x", "eval": "arbitrary JS"}),
    ("bilibili", "search", {"query": "x", "profile": "another-browser"}),
    ("bilibili", "search", {"query": "x", "limit": True}),
    ("bilibili", "search", {"query": "x\x00y"}),
])
def test_model_cannot_escape_command_contract(platform, site, command, arguments):
    registry, context, _ = platform
    result = registry.invoke("opencli_run", dict(site=site, command=command, arguments=arguments), context)
    assert not result.success and result.payload['error']['code'] == 'OPERATION_REJECTED'


def test_shell_metacharacters_are_data_and_cli_options_are_separate(platform, tmp_path):
    registry, context, _ = platform
    target = tmp_path / "injected"
    query = f'Python; touch {target}; $(echo evil) `echo evil`'
    result = run(registry, context, query, limit=3, top=True)
    assert result.success and not target.exists()
    assert result.payload['data'][0]['content'] == query
    assert '--limit=3' in result.payload['data'][0]['argv']
    assert '--top' in result.payload['data'][0]['argv']


def test_empty_auth_failure_and_invalid_response_remain_distinct(platform):
    registry, context, _ = platform
    assert run(registry, context, "empty").payload['data'] == []
    failure = run(registry, context, "login")
    assert not failure.success
    assert failure.payload['error']['code'] == 'AUTH_REQUIRED'
    assert run(registry, context, "broken").payload['error']['code'] == 'OPENCLI_INVALID_RESPONSE'


def test_large_content_is_readable_without_refetch_and_is_tenant_scoped(platform):
    registry, context, service = platform
    response = run(registry, context, "large").payload
    assert response['needs_read']
    result_id = response['result_id']
    read = lambda start, end, ctx=context: registry.invoke('opencli_read_result', {
        'result_id': result_id, 'char_start': start, 'char_end': end}, ctx)
    with pytest.raises(AgentToolFeedbackError) as error:
        read(0, response['total_chars'])
    assert error.value.code == 'RANGE_TOO_LARGE'
    first = read(0, response['suggested_char_end']).payload
    assert first['start'] == 0 and first['end'] < first['total_chars']
    assert not read(0, 10, replace(context, tenant_id='other')).success
    content = first['content']
    position = first['end']
    while position < response['total_chars']:
        part = read(position, min(position + 500, response['total_chars'])).payload
        content += part['content']
        position = part['end']
    assert json.loads(content)['data'][0]['content'] == '内容' * 15000
    service.config = service.config.model_copy(update={'maximum_results': 1})
    run(registry, context, 'large')
    assert not read(0, 10).success


def test_cloud_and_missing_resource_cannot_execute_even_by_direct_call(platform):
    _, context, service = platform
    registry = ChatTools(load_chat_tools('server'), {'opencli': service})
    register_opencli_tools(registry)
    assert not registry.tools(context, maximum_result_bytes=4096)
    assert not registry.invoke('opencli_discover', {}, context).success
    registry = ChatTools(ChatToolsConfig(enabled_features={'platform_research'}), {})
    register_opencli_tools(registry)
    assert registry.invoke('opencli_discover', {}, context).payload['error']['code'] == 'SERVICE_UNAVAILABLE'


def test_missing_installation_and_trusted_environment_override(platform, monkeypatch):
    registry, context, service = platform
    service.config = OpenCLIConfig(command=('/does-not-exist/opencli',), sites={'bilibili': {'search'}})
    assert registry.invoke('opencli_discover', {}, context).payload['error']['code'] == 'OPENCLI_NOT_INSTALLED'
    monkeypatch.setenv('SEEKINO_OPENCLI_COMMAND', json.dumps([sys.executable, '/installed/cli.js']))
    assert load_chat_tools('desktop').opencli.command == (sys.executable, '/installed/cli.js')
    assert load_chat_tools('server').opencli.command == ('opencli',)
    with pytest.raises(ValidationError):
        OpenCLIConfig(command=())


def test_upstream_error_fits_even_small_tool_budget(platform, monkeypatch):
    registry, context, service = platform
    service.maximum_result_bytes = 512
    def fail(*args):
        raise OpenCLIFailure('PLATFORM_FAILURE', '错误' * 10000, '提示' * 10000)
    monkeypatch.setattr(service, '_call', fail)
    tool = next(tool for tool in registry.tools(context, maximum_result_bytes=512) if tool.name == 'opencli_discover')
    response = tool.invoke({})
    assert len(response.encode()) <= 512
    assert json.loads(response)['error']['code'] == 'PLATFORM_FAILURE'


@pytest.mark.parametrize('reason', ['timeout', 'cancel', 'output'])
def test_command_limits_reap_process(tmp_path, reason):
    pid_file = tmp_path / 'pid'
    script = 'import os, time; from pathlib import Path; Path(' + repr(str(pid_file)) + ').write_text(str(os.getpid())); '
    script += "print('x'*100000,flush=True); time.sleep(30)" if reason == 'output' else 'time.sleep(30)'
    event = Event()
    timer = Timer(.3, event.set)
    if reason == 'cancel':
        timer.start()
    started = monotonic()
    try:
        with pytest.raises({'timeout': TimeoutError, 'cancel': AgentModelInvocationError, 'output': OverflowError}[reason]):
            run_local_command([sys.executable, '-c', script], check=ExecutionControl(None, event).check,
                              timeout_seconds=.5 if reason == 'timeout' else 5, maximum_output_bytes=2000)
    finally:
        timer.cancel()
    assert monotonic() - started < 3
    if os.name != 'nt':
        with pytest.raises(ProcessLookupError):
            os.kill(int(pid_file.read_text()), 0)


def test_desktop_audit_admits_only_current_host_argv(tmp_path):
    # Audit hooks cannot be removed: verify inside a fresh interpreter.
    program = '''
import subprocess, sys
from server.desktop.host import enforce_single_process
from server.utils.process import run_local_command
enforce_single_process()
def denied():
    try: subprocess.run([sys.executable,'-c','print(99)'],check=True)
    except PermissionError: return
    raise AssertionError('unapproved process ran')
denied()
result=run_local_command([sys.executable,'-c','print(42)'],check=lambda:None,timeout_seconds=5,maximum_output_bytes=1024)
assert result.stdout.strip()=='42'
denied()
'''
    result = subprocess.run([sys.executable, '-c', program], cwd=Path(__file__).resolve().parents[2],
                            capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
