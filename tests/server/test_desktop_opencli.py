"""The native library entrypoint supplies platform tools to the shared Supervisor."""
import json

import pytest

from tests.server.test_desktop_chat_supervisor import native_chat
from tests.server.test_opencli import platform


def test_library_chat_discovers_skill_and_reads_platform_evidence(native_chat, platform, monkeypatch):
    app, callbacks, models, _stores, kicks, _query = native_chat
    _, _, service = platform
    monkeypatch.setenv('SEEKINO_OPENCLI_COMMAND', json.dumps(service.config.command))
    evidence = []

    def answer(_model, prompt, call):
        assert call['max_model_calls'] is None
        tools = {tool.name: tool for tool in call['tools']}
        assert '宿主平台资料工具实际' in prompt
        assert '对拟入选视频主动获取字幕' in prompt
        discovery = json.loads(tools['opencli_discover'].invoke({}))
        assert discovery['upstream_skill']
        assert 'download_video' in tools and 'get_parse_status' in tools
        schema = json.loads(tools['opencli_describe'].invoke({'site':'bilibili','command':'search'}))
        assert schema['positionals'][0]['name'] == 'query'
        evidence.append(json.loads(tools['opencli_run'].invoke({
            'site':'bilibili','command':'search','arguments':{'query':'Python 条件判断','limit':2}})))
        call['handle_text']('已根据平台资料找到候选；内容还需进一步核对。')

    callbacks.append(answer)
    result = app.call('askLibrary', {'question':'找一些 Python 入门视频','seriesIDs':[],'threadID':''})
    assert not result.get('watchFailure')
    assert kicks[0]['extra_context']['library_scope'] == 'all'
    assert evidence[0]['data'][0]['url'].startswith('https://www.bilibili.com/video/')
    assert models[0].confirmed


@pytest.mark.parametrize('limits_enabled,expected', [(False, None), (True, 3)])
def test_shared_harness_receives_only_explicitly_enabled_call_cap(native_chat, limits_enabled, expected):
    app, callbacks, _models, _stores, _kicks, _query = native_chat
    app.profile.config.agent_runtime.update(limits_enabled=limits_enabled, max_model_calls_per_turn=3)
    observed = []
    def answer(_model, _prompt, call):
        observed.append(call['max_model_calls'])
        call['handle_text']('已完成。')
    callbacks.append(answer)
    result = app.call('askLibrary', {'question':'你好','seriesIDs':[],'threadID':''})
    assert not result.get('watchFailure')
    assert observed == [expected]
