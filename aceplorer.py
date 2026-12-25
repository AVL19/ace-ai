#!/usr/bin/python3
import os as _ace_os, sys as _ace_sys
if _ace_sys.platform.startswith("linux"):
    _ace_os.environ.setdefault("QT_SCALE_FACTOR_ROUNDING_POLICY", "PassThrough")
    if _ace_os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland":
        _ace_os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu")
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

if sys.platform.startswith("linux"):
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu --disable-gpu-compositing --no-sandbox")

from PyQt6.QtCore import QThread, QUrl, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWebEngineCore import QWebEnginePage
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

RELAY_URL = "https://ace-relay.lokhande-aryansh.workers.dev/v1/chat/completions"
CONFIG_PATH = Path.home() / ".config" / "ace" / "config.env"
PREFS_PATH = Path.home() / ".config" / "ace" / "aceplorer_prefs.json"

ENGINES = {
    "BRAVE": "https://search.brave.com/search?q=",
    "GOOGLE": "https://www.google.com/search?q=",
    "DUCKDUCKGO": "https://duckduckgo.com/?q=",
}

APP_QSS = """
QMainWindow, QWidget {
    background-color: #080c14;
    color: #e2e8f0;
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    font-size: 12px;
}
QWidget#topbar {
    background-color: #0b101b;
    border-bottom: 1px solid #1e293b;
}
QWidget#navbar {
    background-color: #0f1623;
    border-bottom: 1px solid #1e293b;
}
QLabel#brand {
    color: #00b4d8;
    font-weight: 800;
    font-size: 13px;
    letter-spacing: 1px;
}
QPushButton, QComboBox {
    background-color: #141d2e;
    color: #e2e8f0;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 5px 11px;
    font-weight: 700;
    font-size: 11px;
}
QPushButton:hover, QComboBox:hover {
    border-color: #00b4d8;
    color: #ffffff;
}
QComboBox#engineBox {
    background-color: #0077b6;
    border-color: #0096c7;
    color: #ffffff;
}
QPushButton#activePill {
    border-color: #00b4d8;
    color: #00b4d8;
    background-color: #0d2538;
}
QPushButton#navBtn {
    background: transparent;
    border: none;
    color: #94a3b8;
    font-size: 14px;
    padding: 4px 8px;
}
QPushButton#navBtn:hover {
    background-color: #141d2e;
    color: #ffffff;
}
QLineEdit#urlBar {
    background-color: #080c14;
    color: #e2e8f0;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 6px 14px;
    font-size: 12px;
}
QLineEdit#urlBar:focus {
    border-color: #00b4d8;
}
QTabWidget::pane {
    border: none;
    background-color: #080c14;
}
QTabBar {
    background-color: #0b101b;
}
QTabBar::tab {
    background-color: #0f1623;
    color: #64748b;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 5px 14px;
    margin: 5px 3px;
    font-weight: 700;
    font-size: 11px;
}
QTabBar::tab:selected {
    background-color: #141d2e;
    color: #f8fafc;
    border-color: #00b4d8;
}
QTextEdit {
    background-color: #0f1623;
    color: #e2e8f0;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 8px;
}
"""


def load_prefs() -> dict:
    if PREFS_PATH.exists():
        try:
            return json.loads(PREFS_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "operator": "Aryansh",
        "engine": "BRAVE",
        "model": "openai/gpt-oss-120b",
        "shield": "strict",
    }


def save_prefs(prefs: dict):
    PREFS_PATH.parent.mkdir(parents=True, exist_ok=True)
    PREFS_PATH.write_text(json.dumps(prefs, indent=2), encoding="utf-8")


def load_ace_key() -> str:
    if os.environ.get("ACE_API_KEY"):
        return os.environ["ACE_API_KEY"].strip()
    if CONFIG_PATH.exists():
        for line in CONFIG_PATH.read_text(encoding="utf-8").splitlines():
            if line.startswith("ACE_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def inspect_pro_shield(raw: str, strict: bool = True):
    text = raw.strip()
    if not text:
        return False, "", "Empty query"
    lower = text.lower()
    if re.match(r"^(javascript|file|data|vbscript):", lower):
        return False, "", f"Blocked unsafe scheme: {text.split(':', 1)[0]}"
    if strict and re.match(r"^https?://\d{1,3}(\.\d{1,3}){3}", lower):
        return False, "", "Strict Heuristics blocked raw IP address URL"
    return True, text, ""


def build_hub_html(operator: str, shield_mode: str) -> str:
    shield_text = (
        "PRO SHIELD: STRICT HEURISTICS ACTIVE"
        if shield_mode == "strict"
        else "PRO SHIELD: HTTPS ENFORCED"
    )
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #080c14;
    color: #e2e8f0;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }}
  .hub-card {{
    background: #0f1623;
    border: 1px solid #1e293b;
    border-radius: 14px;
    padding: 34px 38px;
    width: 92%;
    max-width: 580px;
    box-shadow: 0 24px 50px rgba(0,0,0,0.55);
  }}
  .title {{
    text-align: center;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 0.14em;
    color: #00b4d8;
    margin-bottom: 22px;
  }}
  .row {{ display: flex; gap: 10px; }}
  input {{
    flex: 1;
    background: #080c14;
    border: 1px solid #1e293b;
    color: #e2e8f0;
    padding: 12px 16px;
    border-radius: 8px;
    font-size: 13px;
    outline: none;
  }}
  input:focus {{ border-color: #00b4d8; }}
  button {{
    background: #00b4d8;
    color: #041019;
    border: none;
    padding: 0 22px;
    border-radius: 8px;
    font-weight: 800;
    font-size: 12px;
    letter-spacing: 0.06em;
    cursor: pointer;
  }}
  button:hover {{ background: #0096c7; }}
  .meta {{
    display: flex;
    justify-content: space-between;
    margin-top: 14px;
    font-size: 11px;
    color: #64748b;
  }}
  .meta b {{ color: #00b4d8; }}
  .shield {{ color: #00b4d8; font-weight: 700; }}
  .shortcuts {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    width: 92%;
    max-width: 580px;
    margin-top: 16px;
  }}
  .sc {{
    background: #0f1623;
    border: 1px solid #1e293b;
    color: #e2e8f0;
    padding: 12px;
    border-radius: 10px;
    text-align: center;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
  }}
  .sc:hover {{ border-color: #00b4d8; color: #00b4d8; }}
</style>
</head>
<body>
  <div class="hub-card">
    <div class="title">▲ ACEPLORER</div>
    <div class="row">
      <input id="q" placeholder="Explore web or query Ace AI..." autofocus
             onkeydown="if(event.key==='Enter') submitQuery()" />
      <button onclick="submitQuery()">SEARCH</button>
    </div>
    <div class="meta">
      <span>Operator: <b>{operator}</b></span>
      <span class="shield">🛡 {shield_text}</span>
    </div>
  </div>
  <div class="shortcuts">
    <a class="sc" href="https://github.com">GitHub</a>
    <a class="sc" href="https://www.youtube.com">YouTube</a>
    <a class="sc" href="https://www.reddit.com">Reddit</a>
    <a class="sc" href="https://www.wikipedia.org">Wikipedia</a>
  </div>
  <script>
    function submitQuery() {{
      const val = document.getElementById('q').value.trim();
      if (val) window.location.href = 'ace://query?q=' + encodeURIComponent(val);
    }}
  </script>
</body>
</html>"""


class AceAiThread(QThread):
    completed = pyqtSignal(str)

    def __init__(self, prompt: str, model: str, page_context: str):
        super().__init__()
        self.prompt = prompt
        self.model = model
        self.page_context = page_context

    def run(self):
        key = load_ace_key()
        if not key:
            self.completed.emit("Missing ACE_API_KEY in ~/.config/ace/config.env")
            return
        user_msg = self.prompt
        if self.page_context and not self.page_context.startswith("data:"):
            user_msg = f"[Active Page: {self.page_context}]\n\n{self.prompt}"
        payload = json.dumps({
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are ACE AI inside ACEPLORER 60.0. Give direct, concise answers.",
                },
                {"role": "user", "content": user_msg},
            ],
        }).encode("utf-8")
        req = urllib.request.Request(
            RELAY_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                self.completed.emit(data["choices"][0]["message"]["content"])
        except Exception as exc:
            self.completed.emit(f"ACE Relay error: {exc}")


class ShieldedPage(QWebEnginePage):
    def __init__(self, browser_win, view):
        super().__init__(view)
        self.browser_win = browser_win
        self.view = view

    def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame: bool) -> bool:
        raw = url.toString()
        if raw.startswith("ace://query"):
            parsed = urllib.parse.urlparse(raw)
            q = urllib.parse.parse_qs(parsed.query).get("q", [""])[0]
            if q:
                self.browser_win.handle_input(q, target_view=self.view)
            return False

        if raw.startswith(("about:", "data:")):
            return True

        strict = self.browser_win.prefs.get("shield", "strict") == "strict"
        ok, _, reason = inspect_pro_shield(raw, strict=strict)
        if not ok:
            QMessageBox.warning(self.browser_win, "ACEPLORER Pro Shield", reason)
            return False

        if raw.startswith("http://"):
            upgraded = QUrl("https://" + raw[7:])
            self.view.setUrl(upgraded)
            return False

        return True

    def createWindow(self, win_type):
        return self.browser_win.new_node(open_hub=False).page()


class SettingsDialog(QDialog):
    def __init__(self, parent, prefs: dict):
        super().__init__(parent)
        self.setWindowTitle("NEURAL ARCHITECT SETTINGS")
        self.setMinimumWidth(380)
        layout = QFormLayout(self)

        self.op_edit = QLineEdit(prefs.get("operator", "Aryansh"))
        self.model_box = QComboBox()
        self.model_box.addItem("120B (High-Speed Agentic)", "openai/gpt-oss-120b")
        self.model_box.addItem("1T (Deep Reasoning)", "<WORKING_MODEL_ID>")
        idx = self.model_box.findData(prefs.get("model", "openai/gpt-oss-120b"))
        if idx >= 0:
            self.model_box.setCurrentIndex(idx)

        self.shield_box = QComboBox()
        self.shield_box.addItem("STRICT HEURISTICS ACTIVE", "strict")
        self.shield_box.addItem("HTTPS UPGRADE ONLY", "standard")
        s_idx = self.shield_box.findData(prefs.get("shield", "strict"))
        if s_idx >= 0:
            self.shield_box.setCurrentIndex(s_idx)

        layout.addRow("OPERATOR CALLSIGN:", self.op_edit)
        layout.addRow("ACE AI MODEL TIER:", self.model_box)
        layout.addRow("PRO SHIELD MODE:", self.shield_box)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("SAVE")
        save_btn.setObjectName("activePill")
        cancel_btn = QPushButton("CANCEL")
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addRow(btn_row)


class AceplorerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.prefs = load_prefs()
        self.ai_network_on = False
        self.setWindowTitle("ACEPLORER 60.0 // NEURAL ARCHITECT")
        self.resize(1380, 860)

        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Topbar
        topbar = QWidget()
        topbar.setObjectName("topbar")
        top_layout = QHBoxLayout(topbar)
        top_layout.setContentsMargins(14, 8, 14, 8)
        top_layout.setSpacing(8)

        brand = QLabel("▲ ACEPLORER 60.0")
        brand.setObjectName("brand")

        self.engine_box = QComboBox()
        self.engine_box.setObjectName("engineBox")
        self.engine_box.addItems(["BRAVE", "GOOGLE", "DUCKDUCKGO"])
        self.engine_box.setCurrentText(self.prefs.get("engine", "BRAVE"))
        self.engine_box.currentTextChanged.connect(self.on_engine_changed)

        self.ai_btn = QPushButton("⚙ ACE NETWORK: OFF")
        self.ai_btn.clicked.connect(self.toggle_ai_network)

        settings_btn = QPushButton("⚙ SETTINGS")
        settings_btn.clicked.connect(self.open_settings)

        new_node_btn = QPushButton("+ NEW NODE")
        new_node_btn.clicked.connect(lambda: self.new_node(open_hub=True))

        top_layout.addWidget(brand)
        top_layout.addStretch()
        top_layout.addWidget(self.engine_box)
        top_layout.addWidget(self.ai_btn)
        top_layout.addWidget(settings_btn)
        top_layout.addWidget(new_node_btn)
        outer.addWidget(topbar)

        # Navbar
        navbar = QWidget()
        navbar.setObjectName("navbar")
        nav_layout = QHBoxLayout(navbar)
        nav_layout.setContentsMargins(14, 7, 14, 7)
        nav_layout.setSpacing(6)

        back_btn = QPushButton("←")
        back_btn.setObjectName("navBtn")
        fwd_btn = QPushButton("→")
        fwd_btn.setObjectName("navBtn")
        reload_btn = QPushButton("↻")
        reload_btn.setObjectName("navBtn")
        home_btn = QPushButton("⌂")
        home_btn.setObjectName("navBtn")

        self.url_bar = QLineEdit()
        self.url_bar.setObjectName("urlBar")
        self.url_bar.setPlaceholderText("Search or enter web URL (HTTPS Enforced)...")

        back_btn.clicked.connect(lambda: self.current_view().back())
        fwd_btn.clicked.connect(lambda: self.current_view().forward())
        reload_btn.clicked.connect(lambda: self.current_view().reload())
        home_btn.clicked.connect(lambda: self.load_hub(self.current_view()))
        self.url_bar.returnPressed.connect(lambda: self.handle_input(self.url_bar.text()))

        nav_layout.addWidget(back_btn)
        nav_layout.addWidget(fwd_btn)
        nav_layout.addWidget(reload_btn)
        nav_layout.addWidget(home_btn)
        nav_layout.addWidget(self.url_bar, 1)
        outer.addWidget(navbar)

        # Main splitter: Browser tabs + ACE Network AI drawer
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        outer.addWidget(self.splitter, 1)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_node)
        self.tabs.currentChanged.connect(self.on_tab_changed)
        self.splitter.addWidget(self.tabs)

        # ACE Network Sidebar
        self.ai_drawer = QWidget()
        ai_layout = QVBoxLayout(self.ai_drawer)
        ai_layout.setContentsMargins(10, 10, 10, 10)
        self.ai_header = QLabel("▲ ACE NEURAL RELAY // 120B")
        self.ai_header.setStyleSheet("color: #00b4d8; font-weight: 800; font-size: 12px;")
        self.ai_log = QTextEdit()
        self.ai_log.setReadOnly(True)
        self.ai_log.setPlaceholderText("Ask ACE AI anything or ask about the active tab...")
        self.ai_prompt_box = QLineEdit()
        self.ai_prompt_box.setObjectName("urlBar")
        self.ai_prompt_box.setPlaceholderText("Query ACE AI...")
        self.ai_prompt_box.returnPressed.connect(
            lambda: self.query_ace_ai(self.ai_prompt_box.text())
        )
        ai_layout.addWidget(self.ai_header)
        ai_layout.addWidget(self.ai_log, 1)
        ai_layout.addWidget(self.ai_prompt_box)
        self.ai_drawer.setMaximumWidth(390)
        self.ai_drawer.hide()
        self.splitter.addWidget(self.ai_drawer)

        shortcut_new = QAction(self)
        shortcut_new.setShortcut(QKeySequence("Ctrl+T"))
        shortcut_new.triggered.connect(lambda: self.new_node(open_hub=True))
        self.addAction(shortcut_new)

        self.new_node(open_hub=True)

    def current_view(self) -> QWebEngineView:
        return self.tabs.currentWidget()

    def load_hub(self, view: QWebEngineView):
        html = build_hub_html(
            self.prefs.get("operator", "Aryansh"),
            self.prefs.get("shield", "strict"),
        )
        view.setHtml(html)
        idx = self.tabs.indexOf(view)
        if idx != -1:
            self.tabs.setTabText(idx, "ACEPLORER")
        if view == self.current_view():
            self.url_bar.clear()

    def new_node(self, open_hub: bool = True) -> QWebEngineView:
        view = QWebEngineView()
        page = ShieldedPage(self, view)
        view.setPage(page)
        idx = self.tabs.addTab(view, "ACEPLORER")
        self.tabs.setCurrentIndex(idx)
        view.urlChanged.connect(lambda u, v=view: self.on_url_changed(v, u))
        view.titleChanged.connect(lambda t, v=view: self.on_title_changed(v, t))
        if open_hub:
            self.load_hub(view)
        return view

    def close_node(self, idx: int):
        if self.tabs.count() > 1:
            w = self.tabs.widget(idx)
            self.tabs.removeTab(idx)
            w.deleteLater()

    def on_tab_changed(self, _idx: int):
        view = self.current_view()
        if not view:
            return
        u = view.url().toString()
        self.url_bar.setText("" if u.startswith(("data:", "about:")) else u)

    def on_url_changed(self, view: QWebEngineView, qurl: QUrl):
        u = qurl.toString()
        if view == self.current_view():
            self.url_bar.setText("" if u.startswith(("data:", "about:")) else u)

    def on_title_changed(self, view: QWebEngineView, title: str):
        idx = self.tabs.indexOf(view)
        if idx == -1 or not title:
            return
        if view.url().toString().startswith("data:"):
            self.tabs.setTabText(idx, "ACEPLORER")
        else:
            clean = title.strip().upper()
            self.tabs.setTabText(idx, (clean[:18] + "…") if len(clean) > 19 else clean)

    def on_engine_changed(self, engine: str):
        self.prefs["engine"] = engine
        save_prefs(self.prefs)

    def toggle_ai_network(self):
        self.ai_network_on = not self.ai_network_on
        if self.ai_network_on:
            self.ai_btn.setText("⚙ ACE NETWORK: ON")
            self.ai_btn.setObjectName("activePill")
            self.ai_drawer.show()
            self.ai_prompt_box.setFocus()
        else:
            self.ai_btn.setText("⚙ ACE NETWORK: OFF")
            self.ai_btn.setObjectName("")
            self.ai_drawer.hide()
        self.ai_btn.style().unpolish(self.ai_btn)
        self.ai_btn.style().polish(self.ai_btn)

    def query_ace_ai(self, prompt: str):
        q = prompt.strip()
        if not q:
            return
        self.ai_prompt_box.clear()
        if not self.ai_drawer.isVisible():
            self.toggle_ai_network()
        model = self.prefs.get("model", "openai/gpt-oss-120b")
        tier = "120B" if "120b" in model else "1T"
        self.ai_header.setText(f"▲ ACE NEURAL RELAY // {tier}")
        self.ai_log.append(f"<b style='color:#00b4d8;'>Operator:</b> {q}")
        ctx = self.url_bar.text().strip()
        self.worker = AceAiThread(q, model, ctx)
        self.worker.completed.connect(
            lambda ans: self.ai_log.append(f"<b style='color:#38bdf8;'>ACE ({tier}):</b> {ans}<br>")
        )
        self.worker.start()

    def handle_input(self, raw: str, target_view: QWebEngineView = None):
        view = target_view or self.current_view()
        q = raw.strip()
        if not q:
            return
        if self.ai_network_on or q.startswith("?"):
            self.query_ace_ai(q[1:] if q.startswith("?") else q)
            return

        strict = self.prefs.get("shield", "strict") == "strict"
        ok, clean, reason = inspect_pro_shield(q, strict=strict)
        if not ok:
            QMessageBox.warning(self, "ACEPLORER Pro Shield", reason)
            return

        if clean.startswith("http://"):
            target = "https://" + clean[7:]
        elif clean.startswith("https://"):
            target = clean
        elif "." in clean and " " not in clean:
            target = "https://" + clean
        else:
            base = ENGINES.get(self.engine_box.currentText(), ENGINES["BRAVE"])
            target = base + urllib.parse.quote_plus(clean)

        view.setUrl(QUrl(target))

    def open_settings(self):
        dlg = SettingsDialog(self, self.prefs)
        if dlg.exec():
            self.prefs["operator"] = dlg.op_edit.text().strip() or "Aryansh"
            self.prefs["model"] = dlg.model_box.currentData()
            self.prefs["shield"] = dlg.shield_box.currentData()
            save_prefs(self.prefs)
            for i in range(self.tabs.count()):
                w = self.tabs.widget(i)
                if w.url().toString().startswith("data:"):
                    self.load_hub(w)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_QSS)
    win = AceplorerWindow()
    win.show()
    _aceplorer_enhance_window(win)
    sys.exit(app.exec())



# === ACEPLORER Cross-Platform Polish & Ask ACE (v60.9) ===
_ACEPLORER_CFG = __import__("pathlib").Path.home() / ".config" / "ace"
_ACEPLORER_BOOKMARKS = _ACEPLORER_CFG / "bookmarks.json"
_ACEPLORER_HISTORY = _ACEPLORER_CFG / "history.json"

def _aceplorer_read_key() -> str:
    import os
    from pathlib import Path
    for k in ("ACE_API_KEY", "API_KEY", "ACE_KEY"):
        v = os.environ.get(k, "").strip()
        if v:
            return v
    for cfg in (_ACEPLORER_CFG / "config.env", Path(__file__).resolve().parent / "config.env"):
        if cfg.exists():
            for raw in cfg.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw.strip().removeprefix("export ").strip()
                if line.startswith(("ACE_API_KEY=", "API_KEY=", "ACE_KEY=")):
                    v = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if v:
                        return v
    return ""

def _aceplorer_apply_dark_titlebar(win) -> None:
    import os
    if os.name != "nt":
        return
    try:
        import ctypes
        hwnd = int(win.winId())
        val = ctypes.c_int(1)
        dwmapi = ctypes.windll.dwmapi
        for attr in (20, 19):
            dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val), ctypes.sizeof(val))
    except Exception:
        pass

def _aceplorer_load_json_list(path, default_items):
    import json
    if not path.exists():
        return list(default_items)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else list(default_items)
    except Exception:
        return list(default_items)

def _aceplorer_save_json_list(path, items):
    import json
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(items, indent=2), encoding="utf-8")
    except Exception:
        pass

def _aceplorer_active_view(win):
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    views = win.findChildren(QWebEngineView)
    return next((v for v in views if v.isVisible()), views[0] if views else None)

def _aceplorer_open_ask_dialog(win, selected_text: str = "", default_prompt: str = "") -> None:
    import json, urllib.error, urllib.request
    from PyQt6.QtCore import QThread, pyqtSignal
    from PyQt6.QtWidgets import QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QVBoxLayout

    active_view = _aceplorer_active_view(win)
    if active_view is None and not selected_text:
        return

    dlg = QDialog(win)
    is_sel = bool(selected_text.strip())
    dlg.setWindowTitle("Ask ACE — Selected Text" if is_sel else "Ask ACE — Current Page")
    dlg.resize(560, 460)
    dlg.setStyleSheet(
        "QDialog { background: #18181b; color: #e4e4e7; }"
        "QLineEdit, QTextEdit { background: #27272a; color: #f4f4f5; border: 1px solid #3f3f46; border-radius: 6px; padding: 6px; }"
        "QPushButton { background: #2563eb; color: #ffffff; border: none; border-radius: 6px; padding: 6px 14px; font-weight: bold; }"
        "QPushButton:disabled { background: #3f3f46; color: #a1a1aa; }"
    )
    layout = QVBoxLayout(dlg)
    header_txt = (
        f"Selection ({len(selected_text.strip())} chars)"
        if is_sel
        else f"Page: {active_view.title() or active_view.url().toString()}"
    )
    info = QLabel(header_txt)
    info.setStyleSheet("color: #a1a1aa;")
    layout.addWidget(info)

    row = QHBoxLayout()
    inp = QLineEdit()
    inp.setText(
        default_prompt
        or ("Explain this highlighted text clearly and concisely." if is_sel else "Summarize this page in 5 concise bullet points.")
    )
    btn = QPushButton("Ask ACE")
    row.addWidget(inp)
    row.addWidget(btn)
    layout.addLayout(row)

    out = QTextEdit()
    out.setReadOnly(True)
    out.setPlaceholderText("Click Ask ACE to analyze...")
    layout.addWidget(out)

    class _AceWorker(QThread):
        done = pyqtSignal(str)
        def __init__(self, question: str, ctx_text: str):
            super().__init__(dlg)
            self.question = question
            self.ctx_text = ctx_text
        def run(self):
            key = _aceplorer_read_key()
            if not key:
                self.done.emit("No API key found. Run `ace` and type /key first.")
                return
            relay = "https://ace-relay.lokhande-aryansh.workers.dev/v1/chat/completions"
            label = "Selected Text" if is_sel else "Webpage Content"
            for model in ("openai/gpt-oss-20b", "openai/gpt-oss-120b"):
                body = json.dumps({
                    "model": model,
                    "messages": [
                        {"role": "system", "content": "Answer concisely using the provided text."},
                        {"role": "user", "content": f"{self.question}\n\n--- {label} ---\n{self.ctx_text[:12000]}"},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(
                    relay,
                    data=body,
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "ACEPLORER/60.9"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=30) as r:
                        data = json.loads(r.read().decode("utf-8", errors="ignore"))
                        self.done.emit(data["choices"][0]["message"]["content"])
                        return
                except urllib.error.HTTPError as e:
                    if e.code in (400, 404, 429):
                        continue
                    self.done.emit(f"Relay error: HTTP {e.code}")
                    return
                except Exception as e:
                    self.done.emit(f"Request failed: {e}")
                    return
            self.done.emit("All models are currently busy. Try again in a moment.")

    def _run_with_text(txt: str):
        worker = _AceWorker(inp.text().strip(), txt or "")
        dlg._worker = worker
        def _finish(ans):
            out.setPlainText(ans)
            btn.setEnabled(True)
        worker.done.connect(_finish)
        worker.start()

    def _start_ask():
        if not inp.text().strip():
            return
        btn.setEnabled(False)
        out.setPlainText("Asking ACE...")
        if is_sel:
            _run_with_text(selected_text)
        else:
            active_view.page().toPlainText(_run_with_text)

    btn.clicked.connect(_start_ask)
    inp.returnPressed.connect(_start_ask)
    _aceplorer_apply_dark_titlebar(dlg)
    if is_sel:
        _start_ask()
    dlg.exec()

def _aceplorer_hook_views(win) -> None:
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QMenu
    from PyQt6.QtWebEngineWidgets import QWebEngineView

    for view in win.findChildren(QWebEngineView):
        if getattr(view, "_ace_view_hooked", False):
            continue
        view._ace_view_hooked = True

        def _record_hist(_ok, v=view):
            url = v.url().toString().strip()
            title = (v.title() or url).strip()
            if not url.startswith(("http://", "https://")):
                return
            hist = _aceplorer_load_json_list(_ACEPLORER_HISTORY, [])
            hist = [h for h in hist if h.get("url") != url]
            hist.insert(0, {"title": title[:60], "url": url})
            _aceplorer_save_json_list(_ACEPLORER_HISTORY, hist[:40])

        try:
            view.loadFinished.connect(_record_hist)
        except Exception:
            pass

        view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        def _on_ctx(pos, v=view):
            try:
                menu = v.createStandardContextMenu()
            except Exception:
                menu = QMenu(v)
            sel = (v.selectedText() or "").strip()
            first_act = menu.actions()[0] if menu.actions() else None
            if sel:
                act_ask = menu.addAction("Ask ACE about selection")
                act_exp = menu.addAction("Explain selection with ACE")
                act_ask.triggered.connect(lambda: _aceplorer_open_ask_dialog(win, selected_text=sel, default_prompt="Explain or summarize this highlighted text."))
                act_exp.triggered.connect(lambda: _aceplorer_open_ask_dialog(win, selected_text=sel, default_prompt="Explain this clearly in simple terms."))
                if first_act:
                    menu.insertAction(first_act, act_ask)
                    menu.insertAction(first_act, act_exp)
                    menu.insertSeparator(first_act)
            else:
                act_page = menu.addAction("Ask ACE about this page")
                act_page.triggered.connect(lambda: _aceplorer_open_ask_dialog(win))
                if first_act:
                    menu.insertAction(first_act, act_page)
                    menu.insertSeparator(first_act)
            menu.exec(v.mapToGlobal(pos))

        view.customContextMenuRequested.connect(_on_ctx)

def _aceplorer_enhance_window(win) -> None:
    from PyQt6.QtCore import QTimer, QUrl
    from PyQt6.QtGui import QAction
    from PyQt6.QtWidgets import QMainWindow, QMenu, QToolBar, QToolButton
    if not isinstance(win, QMainWindow) or getattr(win, "_ace_polished", False):
        return
    win._ace_polished = True
    _aceplorer_apply_dark_titlebar(win)

    default_bm = [
        {"title": "ACE 2026 AI Website", "url": "https://sites.google.com/view/ace-ai-/"},
        {"title": "ACE AI (GitHub)", "url": "https://github.com/AVL19/ace-ai"},
        {"title": "ACE Lite (GitHub)", "url": "https://github.com/AVL19/ace-lite-"},
    ]

    try:
        bars = win.findChildren(QToolBar)
        tb = bars[0] if bars else win.addToolBar("ACE")

        # 1. Bookmark toggle button (★)
        bm_toggle = QAction("★", win)
        bm_toggle.setToolTip("Bookmark or unbookmark current page")
        def _toggle_bm():
            v = _aceplorer_active_view(win)
            if not v:
                return
            url = v.url().toString().strip()
            if not url.startswith(("http://", "https://")):
                return
            bms = _aceplorer_load_json_list(_ACEPLORER_BOOKMARKS, default_bm)
            if any(b.get("url") == url for b in bms):
                bms = [b for b in bms if b.get("url") != url]
            else:
                bms.insert(0, {"title": (v.title() or url)[:55], "url": url})
            _aceplorer_save_json_list(_ACEPLORER_BOOKMARKS, bms[:60])
        bm_toggle.triggered.connect(_toggle_bm)
        tb.addAction(bm_toggle)

        # 2. Bookmarks dropdown
        bm_btn = QToolButton(win)
        bm_btn.setText("Bookmarks")
        bm_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        bm_menu = QMenu(bm_btn)
        def _populate_bm():
            bm_menu.clear()
            for item in _aceplorer_load_json_list(_ACEPLORER_BOOKMARKS, default_bm):
                a = bm_menu.addAction(item.get("title") or item.get("url", ""))
                a.triggered.connect(lambda _c=False, u=item.get("url", ""): _aceplorer_active_view(win) and _aceplorer_active_view(win).setUrl(QUrl(u)))
        bm_menu.aboutToShow.connect(_populate_bm)
        bm_btn.setMenu(bm_menu)
        tb.addWidget(bm_btn)

        # 3. History dropdown
        hist_btn = QToolButton(win)
        hist_btn.setText("History")
        hist_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        hist_menu = QMenu(hist_btn)
        def _populate_hist():
            hist_menu.clear()
            items = _aceplorer_load_json_list(_ACEPLORER_HISTORY, [])
            if not items:
                a = hist_menu.addAction("(No history yet)")
                a.setEnabled(False)
                return
            for item in items[:20]:
                a = hist_menu.addAction(item.get("title") or item.get("url", ""))
                a.triggered.connect(lambda _c=False, u=item.get("url", ""): _aceplorer_active_view(win) and _aceplorer_active_view(win).setUrl(QUrl(u)))
        hist_menu.aboutToShow.connect(_populate_hist)
        hist_btn.setMenu(hist_menu)
        tb.addWidget(hist_btn)

        # 4. Ask ACE button
        act = QAction("Ask ACE", win)
        act.setToolTip("Summarize or ask questions about this page")
        act.triggered.connect(lambda: _aceplorer_open_ask_dialog(win))
        tb.addAction(act)
    except Exception:
        pass

    _aceplorer_hook_views(win)
    timer = QTimer(win)
    timer.timeout.connect(lambda: _aceplorer_hook_views(win))
    timer.start(1500)
    win._ace_hook_timer = timer
# === END ACEPLORER Polish ===

if __name__ == "__main__":
    main()
