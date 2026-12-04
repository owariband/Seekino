import json,os,sys
from pathlib import Path
root=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(root))
from server.desktop.host import enforce_single_process
enforce_single_process()
os.environ['QT_MEDIA_BACKEND']='darwin'
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickWindow
from desktop.qt_player import VideoSurface
from desktop.qt_verification import _wait
out=Path(sys.argv[1]).resolve()
r=json.loads((out/'report.json').read_text()); sources={}
for source in r.get('sources', []):
 sources[source['video_id']]=source
for e in r['events']:
 if e['kind']=='tool_end' and e['name']=='read_library_source' and e['success']:
  x=e['result']; sources[x['video_id']]=x
assert sources, 'No verified sources were captured; playback cannot pass without clips.'
app=QGuiApplication(['Seekino collection playback acceptance'])
window=QQuickWindow(); window.resize(640,360)
surface=VideoSurface(window.contentItem()); surface.setWidth(640);surface.setHeight(360);surface.muted=True
results=[]
try:
 window.show()
 for index,source in enumerate(sources.values()):
  start=source['start_ms'];surface.open(source['path'],start,source['duration_ms'])
  _wait(surface,lambda: surface.hasFrame and surface.positionMs>=start+180)
  first=surface.positionMs
  _wait(surface,lambda: surface.positionMs>=first+150)
  frame=window.grabWindow();assert not frame.isNull()
  assert frame.save(str(out/f'playback-{index+1}.png'))
  results.append({'video_id':source['video_id'],'start_ms':start,'first_ms':first,'advanced_ms':surface.positionMs,'has_frame':surface.hasFrame,'error':surface.error})
  surface.close()
finally:
 surface.close();window.hide()
(out/'playback.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results))
