"""Load a persisted Chat in the real QML window and click its source controls."""
import json
import faulthandler
import os
from pathlib import Path
import sys
from time import monotonic
faulthandler.dump_traceback_later(30, repeat=True)

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from server.desktop.host import enforce_single_process
enforce_single_process()
os.environ["QT_MEDIA_BACKEND"] = "darwin"
from PySide6.QtCore import QEventLoop, QPointF, QSettings, QTimer, Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickItem
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtTest import QTest
from desktop.embedding_download import EmbeddingDownload
from desktop.locale import DesktopLocale
from desktop.main import PlatformPreferences, configure_interface_font
from desktop.posters import PosterProvider
from desktop.qt_controller import Workspace
from desktop.qt_player import register_player

out = Path(sys.argv[1]).resolve()
report = json.loads((out / "report.json").read_text())
view = report["answer"]["watch"]
sources = view["messages"][-1].get("sources", [])
assert len(sources) >= 2, "The real Chat must persist its own source cards first."
QSettings.setDefaultFormat(QSettings.Format.IniFormat)
QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, str(out / "gui-settings"))
QQuickStyle.setStyle("Basic")
app = QGuiApplication(["Seekino acceptance"])
app.setOrganizationName("SeekinoAcceptance")
app.setApplicationName("CollectionPlayback")
configure_interface_font(app)
register_player()


class Credentials:
    def read(self, name):
        return os.environ.get(name, "")


workspace = Workspace(Path(report.get("library", out / "library")), credentials=Credentials())
download = EmbeddingDownload(app)
preferences = PlatformPreferences(app)
locale = DesktopLocale(app)
engine = QQmlApplicationEngine()
engine.addImageProvider("posters", PosterProvider())
for name, value in {"workspace": workspace, "embeddingDownload": download,
                    "desktopPlatform": preferences, "desktopLocale": locale}.items():
    engine.rootContext().setContextProperty(name, value)
engine.load(QUrl.fromLocalFile(str(ROOT / "desktop/ui/Main.qml")))
print("QML loaded", flush=True)
window = engine.rootObjects()[0]


def wait(condition):
    deadline = monotonic() + 20
    loop = QEventLoop()
    timer = QTimer()
    timer.setInterval(25)
    timer.timeout.connect(lambda: loop.quit() if condition() or workspace.error or monotonic() >= deadline else None)
    timer.start()
    loop.exec()
    timer.stop()
    assert not workspace.error, workspace.error
    assert condition(), "GUI acceptance timed out"


def click(item):
    assert item and item.isVisible() and item.isEnabled()
    pause(250)
    point = item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toPoint()
    assert window.contentItem().contains(QPointF(point)), "Control is outside the visible window"
    QTest.mouseClick(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)


def pause(milliseconds):
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def descendants(item):
    yield item
    for child in item.childItems():
        yield from descendants(child)


def screenshot(path):
    # Async readback lets Python-backed Qt Quick nodes run on the render thread.
    capture = window.contentItem().grabToImage()
    wait(lambda: not capture.image().isNull())
    assert capture.saveToFile(str(path))


results = []
try:
    window.show()
    wait(lambda: workspace.ready)
    print("Library ready", flush=True)
    for index, source in enumerate(sources):
        window.setProperty("page", "search")
        click(window.findChild(QQuickItem, "libraryConversation"))
        wait(lambda: not workspace.watchBusy and bool(workspace.watchThreadID))
        if workspace.watchThreadID != view["threadID"]:
            workspace.selectWatchThread(view["threadID"], False)
            wait(lambda: not workspace.watchBusy and workspace.watchThreadID == view["threadID"])
        wait(lambda: any(item.property("hint") == "回看这个参考片段" for item in descendants(window.contentItem())))
        cards = [item for item in descendants(window.contentItem())
                 if item.isVisible() and item.property("hint") == "回看这个参考片段"]
        card = next(item for item in cards if str(item.property("text")).startswith(f"[{index + 1}] "))
        # The existing Chat list positions new/loaded messages at the end.
        turns = window.findChild(QQuickItem, "watchChatMessages")
        turns.setProperty("contentY", max(0, turns.property("contentHeight") - turns.height()))
        pause(300)
        screenshot(out / f"gui-card-{index + 1}.png")
        surface = window.findChild(QQuickItem, "playerSurface")
        surface.setProperty("muted", True)
        click(card)
        wait(lambda: window.property("page") == "player" and surface.property("hasFrame"))
        assert workspace.playbackContext["sourceRef"] == source["sourceRef"]
        first = surface.property("positionMs")
        wait(lambda: surface.property("positionMs") >= first + 180)
        assert not surface.property("error")
        screenshot(out / f"gui-playback-{index + 1}.png")
        results.append({"source_ref": source["sourceRef"], "video_id": source["videoID"],
                        "start_ms": source["startMs"], "first_ms": first,
                        "advanced_ms": surface.property("positionMs"), "has_frame": True,
                        "error": surface.property("error")})
        surface.setPlaying(False)
finally:
    download.shutdown()
    workspace.shutdown()
    window.hide()
    faulthandler.cancel_dump_traceback_later()
(out / "gui-playback.json").write_text(json.dumps(results, indent=2))
print(json.dumps(results))
