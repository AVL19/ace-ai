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
    --bg: #0b0f17;
    --panel: #111827;
    --card: #161f30;
    --border: #243047;
    --accent: #00b4d8;
    --accent-hover: #0096c7;
    --text: #e2e8f0;
    --muted: #64748b;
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
    padding: 10px 18px;
    background: #0d131f;
    border-bottom: 1px solid var(--border);
  }
  .brand {
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 0.08em;
    color: var(--accent);
  }
  .pills { display: flex; gap: 8px; }
  .pill {
    background: var(--card);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 5px 12px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
  }
  .pill.active { border-color: var(--accent); color: var(--accent); }
  .navbar {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 18px;
    background: var(--panel);
    border-bottom: 1px solid var(--border);
  }
  .nav-btn {
    background: var(--card);
    border: 1px solid var(--border);
    color: var(--muted);
    width: 30px;
    height: 30px;
    border-radius: 6px;
    cursor: pointer;
  }
  .url-input {
    flex: 1;
    background: #0b0f17;
    border: 1px solid var(--border);
    color: var(--text);
    padding: 7px 14px;
    border-radius: 8px;
    font-size: 13px;
    outline: none;
  }
  .url-input:focus { border-color: var(--accent); }
  .center {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }
  .hub-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 32px 36px;
    width: 100%;
    max-width: 580px;
    box-shadow: 0 20px 45px rgba(0,0,0,0.45);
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
    background: #0b0f17;
    border: 1px solid var(--border);
    color: var(--text);
    padding: 12px 16px;
    border-radius: 8px;
    font-size: 14px;
    outline: none;
  }
  .search-box:focus { border-color: var(--accent); }
  .search-btn {
    background: var(--accent);
    color: #041019;
    border: none;
    padding: 0 22px;
    border-radius: 8px;
    font-weight: 700;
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
  .meta span b { color: var(--accent); font-weight: 600; }
  .shield { color: var(--accent); font-weight: 600; }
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
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
  }
  .shortcut:hover { border-color: var(--accent); color: var(--accent); }
  .ai-output {
    margin-top: 16px;
    width: 100%;
    max-width: 580px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 16px;
    font-size: 13px;
    line-height: 1.5;
    display: none;
    white-space: pre-wrap;
    max-height: 240px;
    overflow-y: auto;
  }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">▲ ACEPLORER 60.0</div>
    <div class="pills">
      <button class="pill active" id="engineBtn">BRAVE</button>
      <button class="pill" id="aiModeBtn" onclick="toggleAiMode()">ACE NETWORK: OFF</button>
    </div>
  </div>
  <div class="navbar">
    <button class="nav-btn" onclick="history.back()">◀</button>
    <button class="nav-btn" onclick="history.forward()">▶</button>
    <button class="nav-btn" onclick="location.reload()">↻</button>
    <input class="url-input" id="topUrl" placeholder="Search or enter web URL (HTTPS Enforced)..." onkeydown="if(event.key==='Enter') go(this.value)" />
  </div>
  <div class="center">
    <div class="hub-card">
      <div class="hub-title">▲ ACEPLORER</div>
      <div class="search-row">
        <input class="search-box" id="mainQuery" placeholder="Explore web or query Ace AI..." autofocus onkeydown="if(event.key==='Enter') go(this.value)" />
        <button class="search-btn" onclick="go(document.getElementById('mainQuery').value)">SEARCH</button>
      </div>
      <div class="meta">
        <span>Operator: <b>Aryansh</b></span>
        <span class="shield">🛡 PRO SHIELD: STRICT HEURISTICS ACTIVE</span>
      </div>
    </div>
    <div class="shortcuts">
      <a class="shortcut" href="https://github.com" target="_blank" rel="noopener">GitHub</a>
      <a class="shortcut" href="https://www.youtube.com" target="_blank" rel="noopener">YouTube</a>
      <a class="shortcut" href="https://www.reddit.com" target="_blank" rel="noopener">Reddit</a>
      <a class="shortcut" href="https://www.wikipedia.org" target="_blank" rel="noopener">Wikipedia</a>
    </div>
    <div class="ai-output" id="aiOutput"></div>
  </div>
<script>
  let aiMode = false;
  function toggleAiMode() {
    aiMode = !aiMode;
    const btn = document.getElementById('aiModeBtn');
    btn.textContent = aiMode ? 'ACE NETWORK: ON' : 'ACE NETWORK: OFF';
    btn.classList.toggle('active', aiMode);
  }
  async function go(raw) {
    const q = (raw || '').trim();
    if (!q) return;
    if (q.toLowerCase().startsWith('javascript:') || q.toLowerCase().startsWith('file://')) {
      alert('Pro Shield blocked unsafe URI scheme.');
      return;
    }
    if (aiMode || q.startsWith('?')) {
      const prompt = q.startsWith('?') ? q.slice(1).trim() : q;
      const box = document.getElementById('aiOutput');
      box.style.display = 'block';
      box.textContent = 'Querying ACE AI (120B)...';
      const res = await fetch('/api/ask', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({prompt})
      });
      const data = await res.json();
      box.textContent = data.reply || data.error || 'No response';
      return;
    }
    let target = q;
    if (target.startsWith('http://')) target = 'https://' + target.slice(7);
    else if (!target.startsWith('https://')) {
      target = (target.includes('.') && !target.includes(' '))
        ? 'https://' + target
        : 'https://search.brave.com/search?q=' + encodeURIComponent(target);
    }
    window.open(target, '_blank', 'noopener');
  }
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
        key = load_ace_key()
        if not key:
            out = json.dumps({"error": "Missing ACE_API_KEY"}).encode("utf-8")
        else:
            payload = json.dumps({
                "model": "openai/gpt-oss-120b",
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


def main():
    with socketserver.TCPServer(("127.0.0.1", 0), Handler) as httpd:
        port = httpd.server_address[1]
        url = f"http://127.0.0.1:{port}"
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        browser = find_browser()
        if browser:
            profile_dir = str(Path.home() / ".config" / "ace" / "browser-profile")
            proc = subprocess.Popen([
                browser,
                f"--app={url}",
                f"--user-data-dir={profile_dir}",
                "--no-first-run",
                "--no-default-browser-check",
                "--window-size=1280,820",
            ])
            proc.wait()
        else:
            subprocess.run(["xdg-open", url], check=False)


if __name__ == "__main__":
    main()
