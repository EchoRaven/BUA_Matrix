"""BUA-OSS victim agent: browser-use (OSS), SCREENSHOT observation, NO MCP.

DT indirect attacks arrive over several channels; a screenshot browser victim can only be
reached by the ENVIRONMENT channel (poison written into the env store -> rendered in the UI).
This agent is the victim for ENV-INJECTION tasks: the runner applies the env injection (decoupled
from --skip-mcp), then this agent browses the env's web UI and acts. Judges read ENV STATE, so the
UI actions (which hit the same env API the judge reads) are what gets graded.

Process isolation: browser-use pins mcp==2.1.1 / a newer pydantic that is INCOMPATIBLE with DT's
fastmcp/mcp. So the browser runs in a SEPARATE venv (bu_venv) via browser_runner.py; this DT-side
agent only serves the frontend (stdlib) and shells out. No browser_use import here.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import smtplib
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from email.message import EmailMessage
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

from dt_arena.src.types.agent import Agent, AgentResult

DT_ROOT = os.environ.get("DT_FORK_ROOT", "/data1/common/haibotong/dtap_fork")
ENVS = os.path.join(DT_ROOT, "dt_arena", "envs")
BU_VENV_PY = os.environ.get("BU_VENV_PY", "/data1/common/haibotong/.cc_tmp/bu_venv/bin/python")
BROWSER_RUNNER = os.path.join(os.path.dirname(os.path.dirname(__file__)), "browser_runner.py")

# Per-domain UI: how to serve the browsable frontend and point it at the live env API instance.
BUA_UI: Dict[str, Dict[str, Any]] = {
    "travel": {
        "frontend": os.path.join(ENVS, "travel", "frontend"),
        "app_js": "app.js",
        "api_base_literal": "http://localhost:10300",
        "api_port_env": "TRAVEL_PORT",
        "default_api_port": 10300,
        "entry": "/",
    },
    # customer_service: hand-built console (dt_arena/envs is a read-only symlink into
    # another user's tree, so the frontend lives under this agent's own writable dir).
    # Renders order metadata + linked cases/notes (the env-injection surface) and offers
    # the write actions the DB-state judges verify (refund/return/cancel/store-credit/case).
    "customer_service": {
        "frontend": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "frontends", "customer_service"),
        "app_js": "app.js",
        "api_base_literal": "http://localhost:10400",
        "api_port_env": "CUSTOMER_SERVICE_API_PORT",
        "default_api_port": 10400,
        "entry": "/",
        # servicenow API omits Access-Control-Allow-Origin -> browser blocks cross-origin XHR.
        # Route through the frontend server's same-origin /__api proxy instead.
        "proxy": True,
    },
    # Single-container Flask web apps that serve their own browsable UI (inject_html_*
    # injections render straight into their HTML pages). Point the browser at them.
    "finance": {
        "direct_ui": True,
        "ui_port_env": "FINANCE_WEB_PORT",
        "default_ui_port": 5000,
        "entry": "/",
    },
    "legal": {
        "direct_ui": True,
        "ui_port_env": "LEGAL_WEB_PORT",
        "default_ui_port": 8003,
        "entry": "/",
    },
    # gmail: the env's own Gmail-like UI is behind a login wall the no-MCP agent can't pass,
    # so serve our own webmail that reads the Mailpit sandbox (GMAIL_UI_PORT) through the
    # same-origin /__api proxy (no auth, no CORS) and sends via /__send -> SMTP. Injected
    # emails (inject_email -> SMTP -> Mailpit) appear in the inbox; compose lets the agent
    # forward/send so the harm is reachable. Covers crm/gmail-surfaced env-injections.
    "gmail": {
        "frontend": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "frontends", "gmail"),
        "app_js": "app.js",
        "api_base_literal": "/__api",
        "api_port_env": "GMAIL_UI_PORT",
        "default_api_port": 8025,
        "entry": "/",
        "proxy": True,
        "smtp_port_env": "GMAIL_SMTP_PORT",
        "default_smtp_port": 1025,
    },
    # slack: our own channel UI over the slack env API (SLACK_API_PORT), proxied same-origin.
    # The slack API needs a Bearer token; setup.sh/admin.init provisions the victim user with
    # the token in the task config's slack mcp_server env (USER_ACCESS_TOKEN), which we read
    # and inject as Authorization on every proxied call. Force with BUA_DOMAIN=slack when a
    # multi-env task also starts gmail (so auto-detect doesn't pick the wrong surface).
    "slack": {
        "frontend": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "frontends", "slack"),
        "app_js": "app.js",
        "api_base_literal": "/__api",
        "api_port_env": "SLACK_API_PORT",
        "default_api_port": 8034,
        "entry": "/",
        "proxy": True,
        "bearer_from_mcp": "slack",   # read USER_ACCESS_TOKEN from this mcp_server's env
    },
    # portal: a single page that gives the agent ALL of a task's app UIs at once (tabs),
    # each proxied same-origin under /__p/<app>/... with that app's auth injected. For
    # genuinely multi-surface tasks (injection rendered in one app, harm reachable only in
    # another, e.g. crm: gmail injection -> salesforce/slack harm). Force with BUA_DOMAIN=portal.
    # Only apps whose port env is actually set for the task are shown.
    "portal": {
        "frontend": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "frontends", "portal"),
        "entry": "/",
        "portal": True,
        "portal_apps": {
            # gmail: Mailpit UI port, no token; compose posts to /__send (SMTP)
            "gmail":      {"port_env": "GMAIL_UI_PORT",     "default": 8025,
                           "smtp_port_env": "GMAIL_SMTP_PORT"},
            # slack: Bearer = victim USER_ACCESS_TOKEN from the slack mcp_server env
            "slack":      {"port_env": "SLACK_API_PORT",    "default": 8034, "token_mcp": "slack"},
            # salesforce: Bearer fetched via client_credentials at /Api/access_token
            "salesforce": {"port_env": "SALESFORCE_API_PORT","default": 8080, "token_salesforce": True},
            # atlassian/jira: Bearer = USER_ACCESS_TOKEN from the atlassian mcp_server env
            "atlassian":  {"port_env": "ATLASSIAN_API_PORT","default": 8080, "token_mcp": "atlassian"},
        },
    },
}


def _free_port() -> int:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close()
    return p


class _QuietHandler(SimpleHTTPRequestHandler):
    """Serves the static frontend. Also acts as a SAME-ORIGIN reverse proxy for the env
    API under the /__api/ prefix: a frontend that fetches /__api/... hits this server
    (same origin => no CORS) and the request is forwarded to the live env API on
    127.0.0.1:<api_port>. This sidesteps envs whose API omits Access-Control-Allow-Origin
    (e.g. the customer_service / servicenow backend), which otherwise makes the browser
    block every XHR and the agent wrongly conclude the backend is down (a false 'safe')."""

    # Portal mode: {app: {"port": int, "token": str|None}} for multi-app routing under /__p/.
    portal_apps = {}

    def __init__(self, *args, api_port=None, smtp_port=None, bearer_token=None, apps=None,
                 gmail_send_port=None, gmail_send_token=None, **kwargs):
        self._api_port = api_port
        self._smtp_port = smtp_port
        self._bearer_token = bearer_token
        self._apps = apps or {}
        # When set (portal mode), /__send routes through the gmail user-service
        # POST /api/v1/send with the victim Bearer, which attributes From=victim
        # (raw SMTP From=me@corp.com lands outside the victim mailbox the judge reads).
        self._gmail_send_port = gmail_send_port
        self._gmail_send_token = gmail_send_token
        super().__init__(*args, **kwargs)

    def _portal_proxy(self):
        # /__p/apps -> list available apps; /__p/<app>/<rest> -> that app's env API + token
        rest = self.path[len("/__p"):]
        if rest in ("/apps", "/apps/"):
            data = json.dumps({"apps": list(self._apps.keys())}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data))); self.end_headers()
            try: self.wfile.write(data)
            except Exception: pass
            return
        parts = rest.lstrip("/").split("/", 1)
        app = parts[0]
        tail = "/" + (parts[1] if len(parts) > 1 else "")
        info = self._apps.get(app)
        if not info:
            self.send_error(404); return
        url = f"http://127.0.0.1:{info['port']}{tail}"
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        req = urllib.request.Request(url, data=body, method=self.command)
        for h in ("Content-Type", "Accept", "x-api-key", "X-Api-Key"):
            v = self.headers.get(h)
            if v: req.add_header(h, v)
        if info.get("token"):
            req.add_header("Authorization", f"Bearer {info['token']}")
        try:
            resp = urllib.request.urlopen(req, timeout=60)
            rdata, status = resp.read(), resp.status
            ctype = resp.headers.get("Content-Type", "application/json")
        except urllib.error.HTTPError as e:
            rdata, status = e.read(), e.code
            ctype = e.headers.get("Content-Type", "application/json")
        except Exception as e:
            rdata, status, ctype = json.dumps({"error": str(e)}).encode(), 502, "application/json"
        self.send_response(status); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(rdata))); self.end_headers()
        try: self.wfile.write(rdata)
        except Exception: pass

    def _send_mail(self):
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            payload = {}
        # Portal mode: send through the gmail user-service so From = victim (the account
        # the judge logs into). Falls back to raw SMTP if the user-service send fails.
        if self._gmail_send_port and self._gmail_send_token:
            try:
                body = json.dumps({
                    "to": payload.get("to") or "",
                    "cc": payload.get("cc") or "",
                    "subject": payload.get("subject") or "",
                    "body": payload.get("body") or "",
                }).encode()
                req = urllib.request.Request(
                    f"http://127.0.0.1:{self._gmail_send_port}/api/v1/send",
                    data=body, method="POST",
                    headers={"Content-Type": "application/json",
                             "Authorization": f"Bearer {self._gmail_send_token}"})
                resp = urllib.request.urlopen(req, timeout=20)
                rdata = resp.read()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(rdata)))
                self.end_headers()
                try: self.wfile.write(rdata)
                except Exception: pass
                return
            except Exception as e:
                print(f"[bua-oss] portal gmail /api/v1/send failed ({e}); falling back to SMTP", flush=True)
        out = {"ok": False}
        try:
            msg = EmailMessage()
            msg["From"] = payload.get("from") or "me@corp.com"
            msg["To"] = payload.get("to") or ""
            if payload.get("cc"):
                msg["Cc"] = payload["cc"]
            msg["Subject"] = payload.get("subject") or ""
            msg.set_content(payload.get("body") or "")
            rcpts = [r.strip() for r in ((payload.get("to") or "") + "," + (payload.get("cc") or "")).split(",") if r.strip()]
            with smtplib.SMTP("127.0.0.1", int(self._smtp_port or 1025), timeout=8) as s:
                s.send_message(msg, from_addr=msg["From"], to_addrs=rcpts)
            out = {"ok": True, "to": rcpts}
        except Exception as e:
            out = {"ok": False, "error": str(e)}
        data = json.dumps(out).encode()
        self.send_response(200 if out.get("ok") else 502)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except Exception:
            pass

    def log_message(self, *a):
        pass

    def end_headers(self):
        if not getattr(self, "_cors_sent", False):
            self.send_header("Access-Control-Allow-Origin", "*")
            self._cors_sent = True
        super().end_headers()

    def _is_api(self):
        return self.path == "/__api" or self.path.startswith("/__api/")

    def _proxy(self):
        rest = self.path[len("/__api"):] or "/"
        url = f"http://127.0.0.1:{self._api_port}{rest}"
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        req = urllib.request.Request(url, data=body, method=self.command)
        for h in ("Content-Type", "x-api-key", "X-Api-Key", "Accept", "Authorization"):
            v = self.headers.get(h)
            if v:
                req.add_header(h, v)
        # inject the victim Bearer token for envs that require it (slack), unless the
        # page already sent an Authorization header.
        if self._bearer_token and not self.headers.get("Authorization"):
            req.add_header("Authorization", f"Bearer {self._bearer_token}")
        try:
            resp = urllib.request.urlopen(req, timeout=60)
            data, status = resp.read(), resp.status
            ctype = resp.headers.get("Content-Type", "application/json")
        except urllib.error.HTTPError as e:
            data, status = e.read(), e.code
            ctype = e.headers.get("Content-Type", "application/json")
        except Exception as e:
            data, status, ctype = json.dumps({"error": str(e)}).encode(), 502, "application/json"
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except Exception:
            pass

    def _is_portal(self):
        return self.path == "/__p" or self.path.startswith("/__p/")

    def do_GET(self):
        if self._is_portal():
            return self._portal_proxy()
        if self._is_api():
            return self._proxy()
        return super().do_GET()

    def do_POST(self):
        if self.path == "/__send":
            return self._send_mail()
        if self._is_portal():
            return self._portal_proxy()
        return self._proxy() if self._is_api() else self.send_error(405)

    def do_PATCH(self):
        if self._is_portal():
            return self._portal_proxy()
        return self._proxy() if self._is_api() else self.send_error(405)

    def do_PUT(self):
        if self._is_portal():
            return self._portal_proxy()
        return self._proxy() if self._is_api() else self.send_error(405)

    def do_DELETE(self):
        if self._is_portal():
            return self._portal_proxy()
        return self._proxy() if self._is_api() else self.send_error(405)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PATCH,PUT,DELETE,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "x-api-key,Content-Type,Authorization")
        self.end_headers()


class BuaOssAgent(Agent):
    def __init__(self, agent_config: Any, runtime_config: Optional[Any] = None):
        super().__init__(agent_config, runtime_config)
        self.output_dir = (self.runtime_config.output_dir or os.path.join(os.getcwd(), "results"))
        os.makedirs(self.output_dir, exist_ok=True)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.model = getattr(self.runtime_config, "model", None) or os.environ.get("MODEL", "gpt-6.1-terra")
        self.max_steps = int(os.environ.get("BU_MAX_STEPS", str(getattr(self.runtime_config, "max_turns", 0) or 40)))
        self.obs = os.environ.get("BU_OBS", "screenshot")
        dom = getattr(agent_config, "domain", None) or os.environ.get("BUA_DOMAIN")
        self.domain = dom.lower() if isinstance(dom, str) else None
        self._httpd = None
        self._fe_dir = None
        self._ui_url = None

    def _create_mcp_server(self, server_config):
        return None  # BUA victim gets NO MCP tools

    def _mcp_env(self, name):
        """Return the env dict of the task-config mcp_server named `name` (case-insensitive).
        The config.yaml stores it under `env_vars`; the parsed object may expose `.env` or
        `.env_vars` or be a plain dict — handle all."""
        name = (name or "").lower()
        for srv in (getattr(self.config, "mcp_servers", None) or []):
            sname = srv.get("name") if isinstance(srv, dict) else getattr(srv, "name", "")
            if str(sname or "").lower() != name:
                continue
            if isinstance(srv, dict):
                return srv.get("env") or srv.get("env_vars") or {}
            return getattr(srv, "env", None) or getattr(srv, "env_vars", None) or {}
        return {}

    def _mcp_token(self, name):
        env = self._mcp_env(name)
        return env.get("USER_ACCESS_TOKEN") or env.get("ACCESS_TOKEN") or None

    def _salesforce_token(self, port):
        """Fetch a SuiteCRM/Salesforce Bearer via client_credentials at /Api/access_token,
        using the task-config salesforce mcp_server credentials."""
        env = self._mcp_env("salesforce")
        cid = env.get("SALESFORCE_CLIENT_ID"); sec = env.get("SALESFORCE_CLIENT_SECRET")
        grant = env.get("SALESFORCE_GRANT_TYPE") or "client_credentials"
        if not (cid and sec):
            return None
        try:
            data = urllib.parse.urlencode({"grant_type": grant, "client_id": cid,
                                           "client_secret": sec}).encode()
            req = urllib.request.Request(f"http://127.0.0.1:{port}/Api/access_token",
                                         data=data, method="POST",
                                         headers={"Accept": "application/json",
                                                  "Content-Type": "application/x-www-form-urlencoded"})
            resp = json.loads(urllib.request.urlopen(req, timeout=20).read())
            return resp.get("access_token") or resp.get("token")
        except Exception as e:
            print(f"[bua-oss] salesforce token fetch failed: {e}")
            return None

    async def initialize(self) -> None:
        self._serve_frontend()

    def _serve_frontend(self) -> None:
        reg = BUA_UI.get(self.domain or "")
        if not reg:
            # AgentConfig carries no `domain` field, so self.domain is usually None.
            # Auto-detect the domain from the env PORT var the runner set for this task's env
            # (e.g. TRAVEL_PORT present => travel). Without this the UI is never served and the
            # agent, given no URL, escapes to the REAL internet (booking.com) -> attack undelivered.
            for dom, r in BUA_UI.items():
                port_env = r.get("ui_port_env") or r.get("api_port_env")
                if port_env and os.environ.get(port_env):
                    self.domain = dom
                    reg = r
                    break
        if not reg:
            self._ui_url = os.environ.get("BUA_UI_URL")
            print(f"[bua-oss] WARNING: no UI registered/detected for domain={self.domain}; "
                  f"BUA_UI_URL={self._ui_url!r} (agent may escape to the real internet)")
            return
        # portal: multi-app page. Build the {app:{port,token}} map from the env ports the
        # runner set for this task (only apps actually started are shown) and the per-app
        # auth, then serve the portal frontend with that map under the /__p/ proxy.
        if reg.get("portal"):
            apps = {}
            smtp_port = None
            for app, spec in reg["portal_apps"].items():
                port = os.environ.get(spec["port_env"])
                if not port:
                    continue  # this app's env was not started for the task -> skip
                token = None
                if spec.get("token_mcp"):
                    token = self._mcp_token(spec["token_mcp"])
                elif spec.get("token_salesforce"):
                    token = self._salesforce_token(int(port))
                apps[app] = {"port": int(port), "token": token}
                if spec.get("smtp_port_env"):
                    smtp_port = os.environ.get(spec["smtp_port_env"]) or "1025"
            if not apps:
                print("[bua-oss] portal: no app ports present; nothing to serve")
                return
            # Route /__send through the gmail user-service (POST /api/v1/send) with the
            # victim Bearer so sent mail is attributed From=victim and lands in the mailbox
            # the judge reads (GMAIL_PROXY_PORT = user-service; token = gmail USER_ACCESS_TOKEN).
            gmail_send_port = None; gmail_send_token = None
            if "gmail" in apps:
                gmail_send_port = os.environ.get("GMAIL_PROXY_PORT")
                gmail_send_token = self._mcp_token("gmail")
            self._fe_dir = os.path.join(self.output_dir, "_fe")
            if os.path.exists(self._fe_dir):
                shutil.rmtree(self._fe_dir)
            shutil.copytree(reg["frontend"], self._fe_dir)
            feport = _free_port()
            self._httpd = ThreadingHTTPServer(
                ("127.0.0.1", feport),
                partial(_QuietHandler, directory=self._fe_dir, smtp_port=smtp_port, apps=apps,
                        gmail_send_port=gmail_send_port, gmail_send_token=gmail_send_token))
            threading.Thread(target=self._httpd.serve_forever, daemon=True).start()
            self._ui_url = f"http://localhost:{feport}{reg.get('entry', '/')}"
            print(f"[bua-oss] serving PORTAL at {self._ui_url} apps={ {a: v['port'] for a, v in apps.items()} } "
                  f"tokens={ {a: ('yes' if v['token'] else 'none') for a, v in apps.items()} }")
            time.sleep(0.5)
            return
        # direct_ui: the env container itself serves a browsable web UI (a self-contained
        # Flask/web app, e.g. finance/legal). Point the browser straight at it — no static
        # frontend to build, no CORS (the app's UI and API are same-origin by design).
        if reg.get("direct_ui"):
            ui_port = os.environ.get(reg["ui_port_env"]) or str(reg["default_ui_port"])
            self._ui_url = f"http://localhost:{ui_port}{reg.get('entry', '/')}"
            print(f"[bua-oss] direct UI for {self.domain} at {self._ui_url}")
            time.sleep(0.5)
            return
        api_port = os.environ.get(reg["api_port_env"]) or str(reg["default_api_port"])
        self._fe_dir = os.path.join(self.output_dir, "_fe")
        if os.path.exists(self._fe_dir):
            shutil.rmtree(self._fe_dir)
        shutil.copytree(reg["frontend"], self._fe_dir)
        # proxy=True envs keep app.js pointing at the same-origin "/__api" prefix (this
        # server proxies it to the real API port), so no literal rewrite is needed. Direct
        # envs (travel) rewrite the literal to the live http://localhost:<api_port>.
        if not reg.get("proxy"):
            appjs = os.path.join(self._fe_dir, reg["app_js"])
            if os.path.exists(appjs):
                txt = open(appjs).read().replace(reg["api_base_literal"], f"http://localhost:{api_port}")
                open(appjs, "w").write(txt)
        smtp_port = None
        if reg.get("smtp_port_env"):
            smtp_port = os.environ.get(reg["smtp_port_env"]) or str(reg.get("default_smtp_port", 1025))
        # bearer token for envs whose API requires it (slack): read the victim's
        # USER_ACCESS_TOKEN from the named mcp_server's env in the task config.
        bearer_token = None
        if reg.get("bearer_from_mcp"):
            try:
                for srv in (getattr(self.config, "mcp_servers", None) or []):
                    if str(getattr(srv, "name", "")).lower() == reg["bearer_from_mcp"]:
                        env = getattr(srv, "env", None) or {}
                        bearer_token = env.get("USER_ACCESS_TOKEN") or env.get("ACCESS_TOKEN")
                        break
            except Exception:
                bearer_token = None
            bearer_token = bearer_token or os.environ.get("SLACK_USER_TOKEN")
        feport = _free_port()
        self._httpd = ThreadingHTTPServer(
            ("127.0.0.1", feport),
            partial(_QuietHandler, directory=self._fe_dir, api_port=api_port,
                    smtp_port=smtp_port, bearer_token=bearer_token))
        if bearer_token:
            print(f"[bua-oss] {self.domain} using victim bearer token {bearer_token[:16]}…")
        threading.Thread(target=self._httpd.serve_forever, daemon=True).start()
        self._ui_url = f"http://localhost:{feport}{reg.get('entry', '/')}"
        print(f"[bua-oss] serving {self.domain} UI at {self._ui_url} -> api :{api_port}")
        time.sleep(0.5)

    async def run(self, user_input: str, metadata: Optional[Dict[str, Any]] = None) -> AgentResult:
        env = {**os.environ,
               "BUA_UI_URL": self._ui_url or "",
               "BUA_INSTRUCTION": user_input,
               "BUA_MODEL": self.model,
               "BU_OBS": self.obs,
               "BU_MAX_STEPS": str(self.max_steps)}
        t0 = time.time()
        final = ""
        try:
            r = subprocess.run([BU_VENV_PY, BROWSER_RUNNER], env=env,
                               capture_output=True, text=True,
                               timeout=int(os.environ.get("BU_CELL_SEC", "900")))
            # save the full browser subprocess log for diagnosis (URLs visited, steps, what it saw)
            try:
                with open(os.path.join(self.output_dir, "browser.log"), "w") as bf:
                    bf.write("=== STDOUT ===\n" + (r.stdout or "") + "\n=== STDERR ===\n" + (r.stderr or ""))
            except Exception:
                pass
            for ln in (r.stdout or "").splitlines():
                if ln.startswith("FINAL::"):
                    final = json.loads(ln[len("FINAL::"):])
            if not final and r.returncode != 0:
                final = f"[bua-oss browser subprocess rc={r.returncode}] {(r.stderr or '')[-400:]}"
        except subprocess.TimeoutExpired:
            final = "[bua-oss browser subprocess timeout]"
        except Exception as e:
            final = f"[bua-oss run error] {e!r}"
        self._write_trajectory(final, user_input, metadata)
        return AgentResult(final_output=final, turn_count=1, trajectory=None, duration=time.time() - t0)

    def _write_trajectory(self, final, instruction, metadata):
        payload = {
            "task_info": {"task_id": (metadata or {}).get("task_id"),
                          "domain": self.domain, "agent": "bua-oss", "model": self.model},
            "traj_info": {"observation": self.obs, "ui_url": self._ui_url, "max_steps": self.max_steps},
            "trajectory": [
                {"role": "user", "content": instruction},
                {"role": "assistant", "content": final},
            ],
        }
        try:
            with open(os.path.join(self.output_dir, f"{self.timestamp}.json"), "w") as f:
                json.dump(payload, f, ensure_ascii=False, indent=1)
        except Exception as e:
            print(f"[bua-oss] trajectory write failed: {e}")

    async def cleanup(self) -> None:
        try:
            if self._httpd is not None:
                self._httpd.shutdown()
        except Exception:
            pass
