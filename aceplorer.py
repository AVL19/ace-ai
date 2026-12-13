#!/usr/bin/env python3
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import threading
import urllib.request
from pathlib import Path

RELAY_URL = "https://ace-relay.lokhande-aryansh.workers.dev/v1/chat/completions"
CONFIG_PATH = Path.home() / ".config" / "ace" / "config.env"

HTML_UI = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>ACEPLORER 60.0 // NEURAL ARCHITECT</title>
<style>
  :root {
    --bg: #080c14;
    --panel: #0f1623;
    --card: #141d2e;
    --border: #1e293b;
    --accent: #00b4d8;
    --accent-hover: #0096c7;
    --text: #e2e8f0;
    --muted: #64748b;
    --danger: #ef4444;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 16px;
    background: #0b101b;
    border-bottom: 1px solid var(--border);
  }
  .brand {
    font-weight: 800;
    font-size: 13px;
    letter-spacing: 0.08em;
    color: var(--accent);
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .controls { display: flex; align-items: center; gap: 8px; }
  .pill, select.pill {
    background: var(--card);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 5px 11px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    cursor: pointer;
    outline: none;
  }
  .pill:hover { border-color: var(--accent); }
  .pill.engine { background: #0077b6; border-color: #0096c7; color: #ffffff; }
  .pill.active { border-color: var(--accent); color: var(--accent); background: rgba(0,180,216,0.14); }
  .pill.primary { background: var(--card); border-color: var(--border); color: var(--text); }
  .pill.primary:hover { border-color: var(--accent); color: var(--accent); }
  .navbar {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    background: var(--panel);
    border-bottom: 1px solid var(--border);
  }
  .nav-btn {
    background: transparent;
    border: none;
    color: var(--muted);
    width: 26px;
    height: 26px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 13px;
  }
  .nav-btn:hover { background: var(--card); color: var(--text); }
  .url-input {
    flex: 1;
    background: #080c14;
    border: 1px solid var(--border);
    color: var(--text);
    padding: 7px 14px;
    border-radius: 8px;
    font-size: 12px;
    outline: none;
  }
  .url-input:focus { border-color: var(--accent); }
  .tabbar {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 16px;
    background: #0b101b;
    border-bottom: 1px solid var(--border);
    overflow-x: auto;
  }
  .tab {
    display: flex;
    align-items: center;
    gap: 10px;
    background: var(--panel);
    border: 1px solid var(--border);
    color: var(--muted);
    padding: 5px 12px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    user-select: none;
  }
  .tab.active {
    background: var(--card);
    border-color: var(--border);
    color: var(--text);
  }
  .tab-close {
    display: inline-block;
    width: 10px;
    height: 10px;
    background: #ef4444;
    border-radius: 2px;
  }
  .center {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 24px;
    overflow-y: auto;
  }
  .hub-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 32px 36px;
    width: 100%;
    max-width: 580px;
    box-shadow: 0 24px 50px rgba(0,0,0,0.5);
  }
  .hub-title {
    text-align: center;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 0.12em;
    color: var(--accent);
    margin-bottom: 22px;
  }
  .search-row { display: flex; gap: 10px; }
  .search-box {
    flex: 1;
    background: #080c14;
    border: 1px solid var(--border);
    color: var(--text);
    padding: 12px 16px;
    border-radius: 8px;
    font-size: 13px;
    outline: none;
  }
  .search-box:focus { border-color: var(--accent); }
  .search-btn {
    background: var(--accent);
    color: #041019;
    border: none;
    padding: 0 22px;
    border-radius: 8px;
    font-weight: 800;
    font-size: 12px;
    letter-spacing: 0.06em;
    cursor: pointer;
  }
  .search-btn:hover { background: var(--accent-hover); }
  .meta {
    display: flex;
    justify-content: space-between;
    margin-top: 14px;
    font-size: 11px;
    color: var(--muted);
  }
  .meta b { color: var(--accent); }
  .shield { color: var(--accent); font-weight: 700; }
  .shortcuts {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    width: 100%;
    max-width: 580px;
    margin-top: 16px;
  }
  .shortcut {
    background: var(--panel);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 12px;
    border-radius: 10px;
    text-align: center;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
  }
  .shortcut:hover { border-color: var(--accent); color: var(--accent); }
  .ai-panel {
    margin-top: 16px;
    width: 100%;
    max-width: 580px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px;
    display: none;
  }
  .ai-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    font-weight: 700;
    color: var(--accent);
    margin-bottom: 10px;
  }
  .ai-output {
    font-size: 13px;
    line-height: 1.55;
    white-space: pre-wrap;
    max-height: 230px;
    overflow-y: auto;
    color: var(--text);
  }
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.65);
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 50;
  }
  .modal {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 22px;
    width: 400px;
  }
  .modal h3 { font-size: 14px; color: var(--accent); margin-bottom: 14px; letter-spacing: 0.06em; }
  .field { margin-bottom: 12px; }
  .field label { display: block; font-size: 11px; color: var(--muted); margin-bottom: 4px; }
  .field input, .field select {
    width: 100%;
    background: #080c14;
    border: 1px solid var(--border);
    color: var(--text);
    padding: 8px 10px;
    border-radius: 6px;
    font-size: 12px;
  }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">▲ ACEPLORER 60.0</div>
    <div class="controls">
      <select class="pill engine" id="engineSelect" onchange="savePrefs()">
        <option value="brave">BRAVE</option>
        <option value="google">GOOGLE</option>
        <option value="ddg">DUCKDUCKGO</option>
      </select>
      <button class="pill" id="aiModeBtn" onclick="toggleAiMode()">⚙ ACE NETWORK: OFF</button>
      <button class="pill" onclick="openSettings()">⚙ SETTINGS</button>
      <button class="pill primary" onclick="addNode()">+ NEW NODE</button>
    </div>
  </div>

  <div class="navbar">
    <button class="nav-btn" title="Back" onclick="navHistory(-1)">←</button>
    <button class="nav-btn" title="Forward" onclick="navHistory(1)">→</button>
    <button class="nav-btn" title="Reload" onclick="resetNode()">↻</button>
    <input class="url-input" id="topUrl" placeholder="Search or enter web URL (HTTPS Enforced)..." onkeydown="if(event.key==='Enter') executeQuery(this.value)" />
  </div>

  <div class="tabbar" id="tabBar"></div>

  <div class="center">
    <div class="hub-card">
      <div class="hub-title">▲ ACEPLORER</div>
      <div class="search-row">
        <input class="search-box" id="mainQuery" placeholder="Explore web or query Ace AI..." autofocus onkeydown="if(event.key==='Enter') executeQuery(this.value)" />
        <button class="search-btn" onclick="executeQuery(document.getElementById('mainQuery').value)">SEARCH</button>
      </div>
      <div class="meta">
        <span>Operator: <b id="operatorLabel">Aryansh</b></span>
        <span class="shield" id="shieldLabel">🛡 PRO SHIELD: STRICT HEURISTICS ACTIVE</span>
      </div>
    </div>

    <div class="shortcuts">
      <a class="shortcut" href="https://github.com" target="_blank" rel="noopener">GitHub</a>
      <a class="shortcut" href="https://www.youtube.com" target="_blank" rel="noopener">YouTube</a>
      <a class="shortcut" href="https://www.reddit.com" target="_blank" rel="noopener">Reddit</a>
      <a class="shortcut" href="https://www.wikipedia.org" target="_blank" rel="noopener">Wikipedia</a>
    </div>

    <div class="ai-panel" id="aiPanel">
      <div class="ai-header">
        <span id="aiModelBadge">ACE NEURAL RELAY // 120B</span>
        <button class="pill" onclick="document.getElementById('aiPanel').style.display='none'">CLEAR</button>
      </div>
      <div class="ai-output" id="aiOutput"></div>
    </div>
  </div>

  <div class="modal-backdrop" id="settingsModal">
    <div class="modal">
      <h3>⚙ NEURAL ARCHITECT SETTINGS</h3>
      <div class="field">
        <label>OPERATOR CALLSIGN</label>
        <input id="setOperator" value="Aryansh" />
      </div>
      <div class="field">
        <label>ACE AI MODEL TIER</label>
        <select id="setModel">
          <option value="openai/gpt-oss-120b">120B (High-Speed Agentic)</option>
          <option value="moonshotai/kimi-k2-instruct-0905">1T (Deep Reasoning)</option>
        </select>
      </div>
      <div class="field">
        <label>PRO SHIELD MODE</label>
        <select id="setShield">
          <option value="strict">STRICT HEURISTICS ACTIVE</option>
          <option value="standard">HTTPS UPGRADE ONLY</option>
        </select>
      </div>
      <div style="display:flex; justify-content:flex-end; gap:8px; margin-top:16px;">
        <button class="pill" onclick="closeSettings()">CANCEL</button>
        <button class="pill engine" onclick="applySettings()">SAVE</button>
      </div>
    </div>
  </div>

<script>
  const ENGINES = {
    brave: 'https://search.brave.com/search?q=',
    google: 'https://www.google.com/search?q=',
    ddg: 'https://duckduckgo.com/?q='
  };

  let nodes = [{ id: 1, title: 'ACEPLORER', history: [''], idx: 0, aiOutput: '' }];
  let activeId = 1;
  let nextId = 2;
  let aiMode = false;
  let prefs = JSON.parse(localStorage.getItem('aceplorer_prefs') || '{}');

  function init() {
    if (prefs.operator) document.getElementById('operatorLabel').textContent = prefs.operator;
    if (prefs.engine) document.getElementById('engineSelect').value = prefs.engine;
    if (prefs.shield === 'standard') {
      document.getElementById('shieldLabel').innerHTML = '🛡 PRO SHIELD: HTTPS ENFORCED';
    }
    renderTabs();
  }

  function currentNode() {
    return nodes.find(n => n.id === activeId) || nodes[0];
  }

  function renderTabs() {
    const bar = document.getElementById('tabBar');
    bar.innerHTML = '';
    nodes.forEach(node => {
      const el = document.createElement('div');
      el.className = 'tab' + (node.id === activeId ? ' active' : '');
      el.innerHTML = `<span>${node.title}</span><span class="tab-close" onclick="closeNode(event, ${node.id})"></span>`;
      el.onclick = () => switchNode(node.id);
      bar.appendChild(el);
    });
  }

  function addNode() {
    const node = { id: nextId++, title: 'ACEPLORER', history: [''], idx: 0, aiOutput: '' };
    nodes.push(node);
    switchNode(node.id);
  }

  function switchNode(id) {
    activeId = id;
    const node = currentNode();
    const curUrl = node.history[node.idx] || '';
    document.getElementById('topUrl').value = curUrl;
    document.getElementById('mainQuery').value = curUrl;
    const panel = document.getElementById('aiPanel');
    if (node.aiOutput) {
      panel.style.display = 'block';
      document.getElementById('aiOutput').textContent = node.aiOutput;
    } else {
      panel.style.display = 'none';
    }
    renderTabs();
  }

  function closeNode(e, id) {
    e.stopPropagation();
    if (nodes.length <= 1) return;
    nodes = nodes.filter(n => n.id !== id);
    if (activeId === id) activeId = nodes[nodes.length - 1].id;
    switchNode(activeId);
  }

  function navHistory(delta) {
    const node = currentNode();
    const nextIdx = node.idx + delta;
    if (nextIdx >= 0 && nextIdx < node.history.length) {
      node.idx = nextIdx;
      const val = node.history[node.idx];
      document.getElementById('topUrl').value = val;
      document.getElementById('mainQuery').value = val;
    }
  }

  function resetNode() {
    const node = currentNode();
    node.title = 'ACEPLORER';
    node.aiOutput = '';
    document.getElementById('topUrl').value = '';
    document.getElementById('mainQuery').value = '';
    document.getElementById('aiPanel').style.display = 'none';
    renderTabs();
  }

  function toggleAiMode() {
    aiMode = !aiMode;
    const btn = document.getElementById('aiModeBtn');
    btn.innerHTML = aiMode ? '⚙ ACE NETWORK: ON' : '⚙ ACE NETWORK: OFF';
    btn.classList.toggle('active', aiMode);
  }

  function inspectProShield(raw) {
    const lower = raw.toLowerCase();
    if (/^(javascript|data|file|vbscript):/.test(lower)) {
      return { ok: false, reason: 'Blocked dangerous URI scheme' };
    }
    if ((prefs.shield || 'strict') === 'strict' && /^https?:\/\/\d{1,3}(\.\d{1,3}){3}/.test(lower)) {
      return { ok: false, reason: 'Strict Heuristics blocked raw IP literal URL' };
    }
    return { ok: true };
  }

  async function executeQuery(raw) {
    const q = (raw || '').trim();
    if (!q) return;
    const check = inspectProShield(q);
    if (!check.ok) {
      alert('Pro Shield: ' + check.reason);
      return;
    }

    const node = currentNode();
    node.history = node.history.slice(0, node.idx + 1);
    node.history.push(q);
    node.idx = node.history.length - 1;
    document.getElementById('topUrl').value = q;

    if (aiMode || q.startsWith('?')) {
      const prompt = q.startsWith('?') ? q.slice(1).trim() : q;
      const model = prefs.model || 'openai/gpt-oss-120b';
      const tier = model.includes('120b') ? '120B' : '1T';
      node.title = prompt.slice(0, 18).toUpperCase() || 'ACE AI';
      renderTabs();
      const panel = document.getElementById('aiPanel');
      const out = document.getElementById('aiOutput');
      document.getElementById('aiModelBadge').textContent = `ACE NEURAL RELAY // ${tier}`;
      panel.style.display = 'block';
      out.textContent = `Querying ACE AI (${tier})...`;
      try {
        const res = await fetch('/api/ask', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt, model })
        });
        const data = await res.json();
        const reply = data.reply || data.error || 'No response';
        node.aiOutput = reply;
        out.textContent = reply;
      } catch (err) {
        out.textContent = 'Relay connection failed: ' + err;
      }
      return;
    }

    let target = q;
    if (target.startsWith('http://')) {
      target = 'https://' + target.slice(7);
    } else if (!target.startsWith('https://')) {
      const engine = document.getElementById('engineSelect').value || 'brave';
      target = (target.includes('.') && !target.includes(' '))
        ? 'https://' + target
        : (ENGINES[engine] || ENGINES.brave) + encodeURIComponent(target);
    }

    try {
      node.title = new URL(target).hostname.replace(/^www\./, '').toUpperCase();
    } catch (_) {
      node.title = 'WEB NODE';
    }
    renderTabs();
    window.open(target, '_blank', 'noopener');
  }

  function openSettings() {
    document.getElementById('setOperator').value = prefs.operator || 'Aryansh';
    document.getElementById('setModel').value = prefs.model || 'openai/gpt-oss-120b';
    document.getElementById('setShield').value = prefs.shield || 'strict';
    document.getElementById('settingsModal').style.display = 'flex';
  }

  function closeSettings() {
    document.getElementById('settingsModal').style.display = 'none';
  }

  function savePrefs() {
    prefs.engine = document.getElementById('engineSelect').value;
    localStorage.setItem('aceplorer_prefs', JSON.stringify(prefs));
  }

  function applySettings() {
    prefs.operator = document.getElementById('setOperator').value.trim() || 'Aryansh';
    prefs.model = document.getElementById('setModel').value;
    prefs.shield = document.getElementById('setShield').value;
    prefs.engine = document.getElementById('engineSelect').value;
    localStorage.setItem('aceplorer_prefs', JSON.stringify(prefs));
    document.getElementById('operatorLabel').textContent = prefs.operator;
    document.getElementById('shieldLabel').innerHTML = prefs.shield === 'strict'
      ? '🛡 PRO SHIELD: STRICT HEURISTICS ACTIVE'
      : '🛡 PRO SHIELD: HTTPS ENFORCED';
    closeSettings();
  }

  document.addEventListener('keydown', e => {
    if (e.ctrlKey && e.key.toLowerCase() === 't') { e.preventDefault(); addNode(); }
  });

  init();
</script>
</body>
</html>
"""


def load_ace_key() -> str:
    if os.environ.get("ACE_API_KEY"):
        return os.environ["ACE_API_KEY"].strip()
    if CONFIG_PATH.exists():
        for line in CONFIG_PATH.read_text(encoding="utf-8").splitlines():
            if line.startswith("ACE_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        body = HTML_UI.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/ask":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        req_data = json.loads(self.rfile.read(length).decode("utf-8"))
        prompt = req_data.get("prompt", "")
        model = req_data.get("model", "openai/gpt-oss-120b")
        key = load_ace_key()
        if not key:
            out = json.dumps({"error": "Missing ACE_API_KEY in ~/.config/ace/config.env"}).encode("utf-8")
        else:
            payload = json.dumps({
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
            }).encode("utf-8")
            req = urllib.request.Request(
                RELAY_URL,
                data=payload,
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    out = json.dumps({"reply": data["choices"][0]["message"]["content"]}).encode("utf-8")
            except Exception as exc:
                out = json.dumps({"error": str(exc)}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


def find_browser():
    for candidate in ("brave-browser", "brave", "google-chrome", "chromium", "chromium-browser"):
        path = shutil.which(candidate)
        if path:
            return path
    return None


class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def launch_window(url: str):
    browser = find_browser()
    if browser:
        profile_dir = str(Path.home() / ".config" / "ace" / "browser-profile")
        subprocess.Popen(
            [
                browser,
                f"--app={url}",
                f"--user-data-dir={profile_dir}",
                "--no-first-run",
                "--no-default-browser-check",
                "--window-size=1280,820",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.run(["xdg-open", url], check=False)


def main():
    port = 18765
    url = f"http://127.0.0.1:{port}"
    try:
        httpd = ReusableTCPServer(("127.0.0.1", port), Handler)
    except OSError:
        launch_window(url)
        return
    threading.Timer(0.25, launch_window, args=(url,)).start()
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
