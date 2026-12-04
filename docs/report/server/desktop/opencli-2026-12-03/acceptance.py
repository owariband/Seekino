"""One topic, real Desktop askLibrary, actual provider and installed platform tools."""
import json
import logging
import os
from pathlib import Path
import shlex
import sys
from time import monotonic
import yaml

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from server.desktop.host import enforce_single_process
enforce_single_process()
from server.desktop.app import Application
from server.service.chat_tools import ChatTools
from agent.utils.tool_result import JsonToolResult

mode = sys.argv[1] if len(sys.argv)>1 else 'opencli'
evidence = ROOT/'outputs/opencli-acceptance'/mode
evidence.mkdir(parents=True,exist_ok=True)
library=evidence/'library'
library.mkdir(exist_ok=True)
allowed={'ARK_API_KEY','DEEPSEEK_API_KEY','HTTP_PROXY','HTTPS_PROXY','NO_PROXY'}
secrets={key:os.environ[key] for key in allowed if key in os.environ}
for line in ((ROOT / '.env.local').read_text().splitlines() if (ROOT / '.env.local').is_file() else []):
    key,sep,value=line.removeprefix('export ').partition('=')
    if sep and key.strip() in allowed:
        parts=shlex.split(value,comments=True)
        secrets.setdefault(key.strip(),parts[0] if parts else '')
for key,value in secrets.items():
    if value: os.environ[key]=value
# Configure SEEKINO_OPENCLI_COMMAND before running if opencli is not on PATH.
document=yaml.safe_load((ROOT/'deploy/cloud/models.example.yaml').read_text())
document['models']['vision']['reasoning_effort']='none'
(library/'models.yaml').write_text(yaml.safe_dump(document,allow_unicode=True,sort_keys=False))
if mode.startswith('baseline'):
    import server.desktop.chat_tools as native_tools
    original_load=native_tools.load_chat_tools
    def load(entry):
        config=original_load(entry)
        return config.model_copy(update={'enabled_features':config.enabled_features-{'platform_research'}})
    native_tools.load_chat_tools=load
started=monotonic()
report={'mode':mode,'model':document['models']['vision']['model'],'question':'帮我在 B站找两段适合零基础学习 Python 条件判断的视频，选出值得先看的，告诉我为什么。','events':[]}
def save():
    value=json.dumps(report,ensure_ascii=False,indent=2,default=str)
    for secret in secrets.values():
        if secret: value=value.replace(secret,'<redacted>')
    (evidence/'report.json').write_text(value)
def record(kind,**values):
    item={'kind':kind,'elapsed_s':round(monotonic()-started,3),**values}
    report['events'].append(item)
    save()
    line=json.dumps({k:v for k,v in item.items() if k not in {'result'}},ensure_ascii=False)
    for secret in secrets.values():
        if secret: line=line.replace(secret,'<redacted>')
    print(line[:1800],flush=True)
original_invoke=ChatTools.invoke
def invoke(self,name,arguments,context):
    record('tool_start',name=name,arguments=arguments)
    result=original_invoke(self,name,arguments,context)
    record('tool_end',name=name,success=result.success,result=result.payload)
    return result
ChatTools.invoke=invoke
class Trace(logging.Handler):
    def emit(self,row):
        text=row.getMessage()
        if 'web_search_completed' in text or 'agent_tool_completed' in text:
            record('log',message=text[:1800])
for name in ['agent.chat.common.tool','agent.utils.tool','gateway.web_search']:
    logger=logging.getLogger(name); logger.setLevel(logging.INFO);logger.addHandler(Trace())
from server.desktop import watch_conversation
original_message=watch_conversation._provider_message
def diagnose(error):
    record('exception',type=type(error).__name__,message=str(error)[:1000],cause=str(error.__cause__)[:1000])
    return original_message(error)
watch_conversation._provider_message=diagnose
from gateway.agent_model.deepagents import _GatewayChatModel
original_generate=_GatewayChatModel._generate
def generate(self,*args,**kwargs):
    result=original_generate(self,*args,**kwargs)
    for generation in result.generations:
        record('model_usage',usage=generation.message.usage_metadata,max_model_calls=self._max_model_calls,tools=[call['name'] for call in generation.message.tool_calls])
    return result
_GatewayChatModel._generate=generate
app=Application(library,{k:v for k,v in secrets.items() if k.endswith('API_KEY')})
try:
    record('turn_start')
    report['answer']=app.call('askLibrary',{'question':report['question'],'seriesIDs':[],'threadID':''})
    record('turn_end',failed=bool(report['answer'].get('watchFailure')),text=report['answer'].get('text'))
finally:
    app.call('close',{})
    import sqlite3
    with sqlite3.connect('file:'+str(library/'library.sqlite3')+'?mode=ro',uri=True) as db:
        report['usage']=[{'task_type':row[0],'usage':json.loads(row[1] or '{}'),'metadata':json.loads(row[2] or '{}')} for row in db.execute('select task_type,usage,metadata from model_usage')]
    save()
