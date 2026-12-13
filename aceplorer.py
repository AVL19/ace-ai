#!/usr/bin/env python3
"""
ACEPLORER 60.0 // NEURAL ARCHITECT
Cross-platform (Linux / macOS / Windows) HTTPS-enforced browser & Ace AI hub.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox
import urllib.parse
import urllib.request
import webbrowser

APP_TITLE = "ACEPLORER 60.0 // NEURAL ARCHITECT"
CONFIG_PATH = os.path.expanduser("~/.config/ace/config.env")

# Theme palette
BG_MAIN = "#0b0e14"
BG_BAR = "#111622"
BG_CARD = "#131926"
BG_INPUT = "#0d111a"
BG_BTN = "#1a2234"
BORDER = "#232d42"
TEXT_MAIN = "#e6edf7"
TEXT_DIM = "#7f8ea3"
ACCENT_CYAN = "#22d3ee"
ACCENT_BLUE = "#0ea5e9"
ACCENT_GREEN = "#10b981"
ACCENT_RED = "#ef4444"
ACCENT_ORANGE = "#f97316"

SUSPICIOUS_TLDS = {
    ".online", ".xyz", ".top", ".click", ".gq", ".tk", ".ml", ".cf", ".ga",
    ".work", ".zip", ".mov", ".icu", ".buzz", ".loan", ".rest"
}


def load_ace_config():
    cfg = {
        "ACE_CLOUD_URL": "https://api.groq.com/openai/v1/chat/completions",
        "ACE_CLOUD_MODEL": "openai/gpt-oss-20b",
        "ACE_API_KEY": os.environ.get("ACE_API_KEY", ""),
    }
    if os.path.isfile(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


def detect_browser_engines():
    engines = {}
    if sys.platform == "darwin":
        candidates = {
            "BRAVE": "/Applications/Brave Browser.app",
            "CHROME": "/Applications/Google Chrome.app",
            "SAFARI": "/Applications/Safari.app",
            "FIREFOX": "/Applications/Firefox.app",
        }
        for label, app_path in candidates.items():
            if os.path.exists(app_path):
                engines[label] = ["open", "-a", app_path]
    elif os.name == "nt":
        pf = os.environ.get("ProgramFiles", r"C:\Program Files")
        pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        local = os.environ.get("LOCALAPPDATA", "")
        candidates = {
            "BRAVE": [
                os.path.join(pf, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
                os.path.join(pf86, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
                os.path.join(local, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
            ],
            "CHROME": [
                os.path.join(pf, r"Google\Chrome\Application\chrome.exe"),
                os.path.join(pf86, r"Google\Chrome\Application\chrome.exe"),
                os.path.join(local, r"Google\Chrome\Application\chrome.exe"),
            ],
            "EDGE": [
                os.path.join(pf86, r"Microsoft\Edge\Application\msedge.exe"),
                os.path.join(pf, r"Microsoft\Edge\Application\msedge.exe"),
            ],
        }
        for label, paths in candidates.items():
            for p in paths:
                if os.path.isfile(p):
                    engines[label] = [p]
                    break
    else:
        candidates = {
            "BRAVE": ["brave-browser", "brave"],
            "CHROME": ["google-chrome", "google-chrome-stable", "chromium-browser", "chromium"],
            "FIREFOX": ["firefox"],
        }
        for label, bins in candidates.items():
            for b in bins:
                found = shutil.which(b)
                if found:
                    engines[label] = [found]
                    break
    engines["SYSTEM DEFAULT"] = None
    return engines


def pro_shield_inspect(url_or_query):
    """Enforces HTTPS and checks hostnames against strict heuristic rules."""
    raw = url_or_query.strip()
    if raw.lower().startswith("http://"):
        raw = "https://" + raw[7:]
    elif "://" not in raw and "." in raw and " " not in raw:
        raw = "https://" + raw

    if not raw.startswith("https://"):
        return True, raw, "Search query"

    parsed = urllib.parse.urlparse(raw)
    host = (parsed.hostname or "").lower()
    if not host:
        return False, raw, "Blocked malformed URL."

    # Block raw IP addresses and punycode homograph domains
    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host):
        return False, raw, f"Pro Shield blocked direct IP navigation ({host})."
    if "xn--" in host:
        return False, raw, f"Pro Shield blocked internationalized punycode domain ({host})."

    # Block high-risk disposable TLDs unless explicitly overridden
    for tld in SUSPICIOUS_TLDS:
        if host.endswith(tld):
            return False, raw, f"Pro Shield flagged high-risk TLD '{tld}' on {host}."

    # Detect common brand-impersonation subdomains/hosts (e.g. bestbuy-rtx.online)
    brands = ("paypal", "bestbuy", "apple", "microsoft", "google", "amazon", "bankofamerica", "chase")
    parts = host.split(".")
    registrable = ".".join(parts[-2:]) if len(parts) >= 2 else host
    for b in brands:
        if b in host and not registrable.startswith(b + "."):
            return False, raw, f"Pro Shield blocked suspected '{b}' brand impersonation ({host})."

    return True, raw, "HTTPS Verified"


class AceplorerApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1120x720")
        self.root.minsize(860, 560)
        self.root.configure(bg=BG_MAIN)

        self.cfg = load_ace_config()
        self.engines = detect_browser_engines()
        self.engine_names = list(self.engines.keys())
        self.active_engine = self.engine_names[0]

        self.ace_network_on = False
        self.strict_shield = True
        self.operator_name = os.environ.get("USER") or os.environ.get("USERNAME") or "Operator"

        self.tabs = []
        self.active_tab_idx = 0

        self._build_ui()
        self.add_tab("ACEPLORER", "")

    def _build_ui(self):
        # ── Top Header Bar ──
        top = tk.Frame(self.root, bg=BG_BAR, height=44, highlightbackground=BORDER, highlightthickness=1)
        top.pack(fill=tk.X, side=tk.TOP)
        top.pack_propagate(False)

        tk.Label(
            top, text="▲ ACEPLORER 60.0", bg=BG_BAR, fg=ACCENT_CYAN,
            font=("Segoe UI", 10, "bold")
        ).pack(side=tk.LEFT, padx=(14, 10))

        self.btn_new_node = tk.Button(
            top, text="+ NEW NODE", bg=BG_BTN, fg=TEXT_MAIN, activebackground="#253047",
            activeforeground=ACCENT_CYAN, relief=tk.FLAT, bd=0, padx=10, pady=4,
            font=("Segoe UI", 8, "bold"), cursor="hand2",
            command=lambda: self.add_tab("ACEPLORER", "")
        )
        self.btn_new_node.pack(side=tk.RIGHT, padx=(4, 12))

        self.btn_settings = tk.Button(
            top, text="⚙ SETTINGS", bg=BG_BTN, fg=TEXT_MAIN, activebackground="#253047",
            activeforeground=ACCENT_CYAN, relief=tk.FLAT, bd=0, padx=10, pady=4,
            font=("Segoe UI", 8, "bold"), cursor="hand2", command=self.open_settings
        )
        self.btn_settings.pack(side=tk.RIGHT, padx=4)

        self.btn_network = tk.Button(
            top, text="◈ ACE NETWORK: OFF", bg=BG_BTN, fg=TEXT_DIM, activebackground="#253047",
            activeforeground=ACCENT_CYAN, relief=tk.FLAT, bd=0, padx=10, pady=4,
            font=("Segoe UI", 8, "bold"), cursor="hand2", command=self.toggle_ace_network
        )
        self.btn_network.pack(side=tk.RIGHT, padx=4)

        self.btn_engine = tk.Button(
            top, text=self.active_engine, bg="#102a3a", fg=ACCENT_CYAN, activebackground="#163b52",
            activeforeground=TEXT_MAIN, relief=tk.FLAT, bd=0, padx=12, pady=4,
            font=("Segoe UI", 8, "bold"), cursor="hand2", command=self.cycle_engine
        )
        self.btn_engine.pack(side=tk.RIGHT, padx=4)

        # ── Navigation & HTTPS Address Bar ──
        nav = tk.Frame(self.root, bg=BG_MAIN, height=44)
        nav.pack(fill=tk.X, side=tk.TOP, padx=12, pady=(8, 4))
        nav.pack_propagate(False)

        for sym, cmd in (("◀", self.go_back), ("▶", self.go_forward), ("↻", self.reload_tab)):
            tk.Button(
                nav, text=sym, bg=BG_BTN, fg=TEXT_DIM, relief=tk.FLAT, bd=0, width=3,
                font=("Segoe UI", 9, "bold"), cursor="hand2", command=cmd
            ).pack(side=tk.LEFT, padx=2, ipady=4)

        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(
            nav, textvariable=self.url_var, bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=ACCENT_CYAN,
            relief=tk.FLAT, font=("Consolas", 10), highlightbackground=BORDER, highlightthickness=1
        )
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 4), ipady=6)
        self.url_entry.bind("<Return>", lambda _e: self.navigate(self.url_var.get()))

        # ── Tab Strip ──
        self.tab_bar = tk.Frame(self.root, bg=BG_MAIN, height=30)
        self.tab_bar.pack(fill=tk.X, side=tk.TOP, padx=12)

        # ── Center Workspace Canvas ──
        self.workspace = tk.Frame(self.root, bg=BG_MAIN)
        self.workspace.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        self._render_home_hub()

    def _render_home_hub(self, status_text=None, ai_reply=None):
        for w in self.workspace.winfo_children():
            w.destroy()

        center = tk.Frame(self.workspace, bg=BG_MAIN)
        center.place(relx=0.5, rely=0.46, anchor=tk.CENTER)

        card = tk.Frame(
            center, bg=BG_CARD, padx=34, pady=28,
            highlightbackground=BORDER, highlightthickness=1
        )
        card.pack()

        tk.Label(
            card, text="▲ ACEPLORER", bg=BG_CARD, fg=ACCENT_CYAN,
            font=("Segoe UI", 18, "bold")
        ).pack(pady=(0, 16))

        search_row = tk.Frame(card, bg=BG_CARD)
        search_row.pack(fill=tk.X)

        self.hub_var = tk.StringVar()
        hub_entry = tk.Entry(
            search_row, textvariable=self.hub_var, width=44, bg=BG_INPUT, fg=TEXT_MAIN,
            insertbackground=ACCENT_CYAN, relief=tk.FLAT, font=("Segoe UI", 10),
            highlightbackground=BORDER, highlightthickness=1
        )
        hub_entry.pack(side=tk.LEFT, ipady=7, padx=(0, 8))
        hub_entry.bind("<Return>", lambda _e: self.handle_hub_search())
        hub_entry.focus_set()

        tk.Button(
            search_row, text="SEARCH", bg=ACCENT_BLUE, fg="#041019",
            activebackground=ACCENT_CYAN, relief=tk.FLAT, bd=0, padx=16, pady=7,
            font=("Segoe UI", 9, "bold"), cursor="hand2", command=self.handle_hub_search
        ).pack(side=tk.LEFT)

        meta_row = tk.Frame(card, bg=BG_CARD)
        meta_row.pack(fill=tk.X, pady=(14, 0))

        op_lbl = tk.Frame(meta_row, bg=BG_CARD)
        op_lbl.pack(side=tk.LEFT)
        tk.Label(op_lbl, text="Operator: ", bg=BG_CARD, fg=TEXT_DIM, font=("Segoe UI", 8)).pack(side=tk.LEFT)
        tk.Label(op_lbl, text=self.operator_name, bg=BG_CARD, fg=ACCENT_CYAN, font=("Segoe UI", 8, "bold")).pack(side=tk.LEFT)

        shield_text = "🛡 PRO SHIELD: STRICT HEURISTICS ACTIVE" if self.strict_shield else "🛡 PRO SHIELD: STANDARD"
        shield_fg = ACCENT_CYAN if self.strict_shield else ACCENT_ORANGE
        tk.Label(meta_row, text=shield_text, bg=BG_CARD, fg=shield_fg, font=("Segoe UI", 8, "bold")).pack(side=tk.RIGHT)

        # Quick-launch node buttons
        nodes_row = tk.Frame(center, bg=BG_MAIN)
        nodes_row.pack(pady=(16, 0))

        quick_nodes = [
            ("GitHub", "https://github.com"),
            ("YouTube", "https://www.youtube.com"),
            ("Reddit", "https://www.reddit.com"),
            ("Wikipedia", "https://www.wikipedia.org"),
        ]
        for label, url in quick_nodes:
            tk.Button(
                nodes_row, text=label, bg=BG_CARD, fg=TEXT_MAIN, activebackground=BG_BTN,
                activeforeground=ACCENT_CYAN, relief=tk.FLAT, bd=0, width=13, pady=9,
                font=("Segoe UI", 9), highlightbackground=BORDER, highlightthickness=1,
                cursor="hand2", command=lambda u=url: self.navigate(u)
            ).pack(side=tk.LEFT, padx=6)

        if status_text:
            tk.Label(
                center, text=status_text, bg=BG_MAIN, fg=ACCENT_GREEN,
                font=("Consolas", 9), wraplength=640
            ).pack(pady=(14, 0))

        if ai_reply:
            ans_box = tk.Text(
                center, height=8, width=76, bg=BG_CARD, fg=TEXT_MAIN, relief=tk.FLAT,
                font=("Segoe UI", 9), padx=12, pady=10, wrap=tk.WORD,
                highlightbackground=BORDER, highlightthickness=1
            )
            ans_box.insert("1.0", ai_reply)
            ans_box.configure(state=tk.DISABLED)
            ans_box.pack(pady=(12, 0))

    def add_tab(self, title, url):
        self.tabs.append({"title": title, "url": url, "history": [url] if url else [], "idx": 0 if url else -1})
        self.active_tab_idx = len(self.tabs) - 1
        self.url_var.set(url)
        self._redraw_tabs()
        self._render_home_hub()

    def close_tab(self, idx):
        if len(self.tabs) == 1:
            self.tabs[0] = {"title": "ACEPLORER", "url": "", "history": [], "idx": -1}
            self.url_var.set("")
            self._redraw_tabs()
            self._render_home_hub()
            return
        self.tabs.pop(idx)
        self.active_tab_idx = min(self.active_tab_idx, len(self.tabs) - 1)
        cur = self.tabs[self.active_tab_idx]
        self.url_var.set(cur["url"])
        self._redraw_tabs()

    def switch_tab(self, idx):
        self.active_tab_idx = idx
        cur = self.tabs[idx]
        self.url_var.set(cur["url"])
        self._redraw_tabs()
        self._render_home_hub(status_text=f"Active Node: {cur['url']}" if cur["url"] else None)

    def _redraw_tabs(self):
        for w in self.tab_bar.winfo_children():
            w.destroy()
        for idx, tab in enumerate(self.tabs):
            is_cur = idx == self.active_tab_idx
            bg = BG_CARD if is_cur else BG_BAR
            fg = TEXT_MAIN if is_cur else TEXT_DIM
            pill = tk.Frame(self.tab_bar, bg=bg, highlightbackground=BORDER, highlightthickness=1)
            pill.pack(side=tk.LEFT, padx=(0, 4))
            tk.Button(
                pill, text=tab["title"][:18], bg=bg, fg=fg, relief=tk.FLAT, bd=0, padx=10, pady=3,
                font=("Segoe UI", 8, "bold" if is_cur else "normal"), cursor="hand2",
                command=lambda i=idx: self.switch_tab(i)
            ).pack(side=tk.LEFT)
            tk.Button(
                pill, text="×", bg=bg, fg=ACCENT_RED, relief=tk.FLAT, bd=0, padx=5, pady=3,
                font=("Segoe UI", 8, "bold"), cursor="hand2",
                command=lambda i=idx: self.close_tab(i)
            ).pack(side=tk.LEFT)

    def cycle_engine(self):
        i = (self.engine_names.index(self.active_engine) + 1) % len(self.engine_names)
        self.active_engine = self.engine_names[i]
        self.btn_engine.configure(text=self.active_engine)

    def toggle_ace_network(self):
        self.ace_network_on = not self.ace_network_on
        if self.ace_network_on:
            self.btn_network.configure(text="◈ ACE NETWORK: ON", fg=ACCENT_CYAN)
        else:
            self.btn_network.configure(text="◈ ACE NETWORK: OFF", fg=TEXT_DIM)

    def open_settings(self):
        self.strict_shield = not self.strict_shield
        self._render_home_hub(
            status_text=f"Pro Shield mode set to: {'STRICT HEURISTICS' if self.strict_shield else 'STANDARD'}"
        )

    def go_back(self):
        tab = self.tabs[self.active_tab_idx]
        if tab["idx"] > 0:
            tab["idx"] -= 1
            url = tab["history"][tab["idx"]]
            tab["url"] = url
            self.url_var.set(url)
            self._open_external(url)

    def go_forward(self):
        tab = self.tabs[self.active_tab_idx]
        if tab["idx"] + 1 < len(tab["history"]):
            tab["idx"] += 1
            url = tab["history"][tab["idx"]]
            tab["url"] = url
            self.url_var.set(url)
            self._open_external(url)

    def reload_tab(self):
        tab = self.tabs[self.active_tab_idx]
        if tab["url"]:
            self._open_external(tab["url"])

    def _open_external(self, url):
        cmd = self.engines.get(self.active_engine)
        try:
            if cmd:
                subprocess.Popen(cmd + [url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                webbrowser.open(url)
        except Exception:
            webbrowser.open(url)

    def handle_hub_search(self):
        query = self.hub_var.get().strip()
        if not query:
            return
        if self.ace_network_on and not query.startswith(("http://", "https://")):
            self._render_home_hub(status_text="Querying Ace AI Network...")
            threading.Thread(target=self._query_ace_ai, args=(query,), daemon=True).start()
        else:
            self.navigate(query)

    def _query_ace_ai(self, query):
        api_key = self.cfg.get("ACE_API_KEY", "")
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            self.root.after(0, lambda: self._render_home_hub(status_text="Missing ACE_API_KEY in ~/.config/ace/config.env"))
            return
        try:
            payload = json.dumps({
                "model": self.cfg.get("ACE_CLOUD_MODEL", "openai/gpt-oss-20b"),
                "messages": [
                    {"role": "system", "content": "You are Ace AI inside ACEPLORER 60.0. Give a crisp, direct answer."},
                    {"role": "user", "content": query},
                ],
                "temperature": 0.2,
            }).encode("utf-8")
            req = urllib.request.Request(
                self.cfg["ACE_CLOUD_URL"],
                data=payload,
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            answer = data["choices"][0]["message"]["content"].strip()
            self.root.after(0, lambda: self._render_home_hub(status_text=f"Ace AI Response for: {query}", ai_reply=answer))
        except Exception as e:
            self.root.after(0, lambda: self._render_home_hub(status_text=f"Ace Network error: {e}"))

    def navigate(self, raw_input):
        text = raw_input.strip()
        if not text:
            return

        if self.strict_shield:
            allowed, safe_target, reason = pro_shield_inspect(text)
            if not allowed:
                messagebox.showwarning("ACEPLORER Pro Shield", reason)
                self._render_home_hub(status_text=f"Blocked: {reason}")
                return
        else:
            safe_target = text if "://" in text else ("https://" + text if "." in text and " " not in text else text)

        if not safe_target.startswith("https://"):
            safe_target = "https://search.brave.com/search?q=" + urllib.parse.quote_plus(text)

        host = urllib.parse.urlparse(safe_target).hostname or "NODE"
        tab = self.tabs[self.active_tab_idx]
        tab["title"] = host.replace("www.", "").upper()
        tab["url"] = safe_target
        tab["history"] = tab["history"][: tab["idx"] + 1] + [safe_target]
        tab["idx"] = len(tab["history"]) - 1

        self.url_var.set(safe_target)
        self._redraw_tabs()
        self._render_home_hub(status_text=f"HTTPS Enforced -> Launched {safe_target} via {self.active_engine}")
        self._open_external(safe_target)


def main():
    root = tk.Tk()
    AceplorerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
