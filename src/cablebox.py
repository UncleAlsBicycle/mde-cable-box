"""MDE.tv Cable Box for the TV, with a phone remote. Python standard library only."""
import argparse
import ctypes
import hashlib
import hmac
import json
import msvcrt
import os
import queue
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from ctypes import wintypes as w
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import icon
import mdns
import qr

HERE = Path(__file__).resolve().parent
URL = "https://www.mde.tv/cable-box"
NAME = "cablebox.local"
COMMANDS = {"up", "down", "left", "right", "ok", "back", "info", "full", "site", "chup", "chdown",
            "volup", "voldown", "mute", *"123456789"}
FONTS = {"/font/wide": "FFGothic-TwoTwo.ttf", "/font/condensed": "FFGothic-OneTwoCondensed.ttf"}


# ---------- the browser window ----------

class Browser:
    """Edge, driven over a private pipe, so no debugging port is opened."""

    def __init__(self, profile, hidden=False):
        exe = next((p for p in (
            Path(os.environ.get(v, "C:/")) / "Microsoft/Edge/Application/msedge.exe"
            for v in ("ProgramFiles(x86)", "ProgramFiles")) if p.exists()), None)
        if not exe:
            sys.exit("Microsoft Edge was not found.")
        child_in, self._out = os.pipe()
        self._in, child_out = os.pipe()
        handles = [msvcrt.get_osfhandle(f) for f in (child_in, child_out)]
        for h in handles:
            os.set_handle_inheritable(h, True)
        si = subprocess.STARTUPINFO(lpAttributeList={"handle_list": handles})
        self.proc = subprocess.Popen([
            str(exe), f"--app={URL}", f"--user-data-dir={profile}",
            "--remote-debugging-pipe", f"--remote-debugging-io-pipes={handles[0]},{handles[1]}",
            "--no-first-run", "--no-default-browser-check", "--hide-crash-restore-bubble",
            "--autoplay-policy=no-user-gesture-required", "--auto-accept-this-tab-capture",
            "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
            # No window: the page draws on a pretend full HD screen.
            *(["--headless=new", "--screen-info={1920x1080}"] if hidden else []),
        ], startupinfo=si)
        os.close(child_in)
        os.close(child_out)
        self._id, self._wait, self._lock = 0, {}, threading.Lock()
        self.closed = threading.Event()
        self.session = self.target = None
        self.hidden = hidden
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        buf = b""
        try:
            while chunk := os.read(self._in, 65536):
                buf += chunk
                *msgs, buf = buf.split(b"\0")
                for m in map(json.loads, msgs):
                    if "id" in m:
                        if box := self._wait.pop(m["id"], None):
                            box.put(m)
                    elif (m.get("method") == "Target.targetDestroyed"
                          and m["params"]["targetId"] == self.target):
                        self.closed.set()
        except OSError:
            pass
        self.closed.set()

    def call(self, method, params=None, session=True, timeout=10):
        box = queue.Queue()
        with self._lock:
            self._id += 1
            i = self._id
            self._wait[i] = box
            msg = {"id": i, "method": method, "params": params or {}}
            if session:
                msg["sessionId"] = self.session
            os.write(self._out, json.dumps(msg).encode() + b"\0")
        try:
            r = box.get(timeout=timeout)
        except queue.Empty:
            self._wait.pop(i, None)
            raise TimeoutError(method) from None
        if "error" in r:
            raise RuntimeError(f"{method}: {r['error'].get('message')}")
        return r["result"]

    def attach(self):
        self.call("Target.setDiscoverTargets", {"discover": True}, session=False, timeout=30)
        for _ in range(100):
            pages = [t for t in self.call("Target.getTargets", session=False)["targetInfos"]
                     if t["type"] == "page" and not t["url"].startswith(("edge:", "chrome-extension:"))]
            if pages:
                break
            time.sleep(0.2)
        else:
            sys.exit("The Cable Box window did not open.")
        self.target = pages[0]["targetId"]
        self.session = self.call("Target.attachToTarget", {"targetId": self.target, "flatten": True},
                                 session=False)["sessionId"]
        js = f"window.__cbtvHidden = {json.dumps(self.hidden)};\n" + (HERE / "tv.js").read_text("utf-8")
        self.call("Page.enable")
        self.call("Page.addScriptToEvaluateOnNewDocument", {"source": js})
        self.call("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.js(js)

    def js(self, code, timeout=10):
        r = self.call("Runtime.evaluate", {"expression": code, "returnByValue": True, "userGesture": True,
                                           "awaitPromise": True}, timeout=timeout)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", "page error"))
        return r["result"].get("value")

    def fullscreen(self):
        win = self.call("Browser.getWindowForTarget", {"targetId": self.target}, session=False)
        if win["bounds"].get("windowState") == "minimized":      # must be restored before it can fill the screen
            self.call("Browser.setWindowBounds", {
                "windowId": win["windowId"], "bounds": {"windowState": "normal"}}, session=False)
        if win["bounds"].get("windowState") != "fullscreen":
            self.call("Browser.setWindowBounds", {
                "windowId": win["windowId"], "bounds": {"windowState": "fullscreen"}}, session=False)

    def move_to(self, rect):
        """Move the window onto a screen (physical pixels) and fill it."""
        win = self.call("Browser.getWindowForTarget", {"targetId": self.target}, session=False)
        if win["bounds"].get("windowState") != "normal":
            self.call("Browser.setWindowBounds", {
                "windowId": win["windowId"], "bounds": {"windowState": "normal"}}, session=False)
            time.sleep(0.5)
        hwnd = main_window(self.proc.pid)
        if hwnd:
            left, top, right, bottom = rect
            user32.SetWindowPos(hwnd, None, left + 40, top + 40,
                                (right - left) * 3 // 4, (bottom - top) * 3 // 4, 0x14)
            time.sleep(0.5)
        self.fullscreen()


# ---------- Windows screens ----------

user32 = ctypes.WinDLL("user32", use_last_error=True)
user32.SetWindowPos.argtypes = [w.HWND, w.HWND, *[ctypes.c_int] * 4, w.UINT]


class MONITORINFOEX(ctypes.Structure):
    _fields_ = [("cbSize", w.DWORD), ("rcMonitor", w.RECT), ("rcWork", w.RECT),
                ("dwFlags", w.DWORD), ("szDevice", w.WCHAR * 32)]


def screens():
    """{device name: (left, top, right, bottom)}"""
    found = {}
    proto = ctypes.WINFUNCTYPE(w.BOOL, w.HMONITOR, w.HDC, ctypes.POINTER(w.RECT), w.LPARAM)

    def each(mon, _dc, _rect, _data):
        mi = MONITORINFOEX(cbSize=ctypes.sizeof(MONITORINFOEX))
        if user32.GetMonitorInfoW(w.HMONITOR(mon), ctypes.byref(mi)):
            r = mi.rcMonitor
            found[mi.szDevice] = (r.left, r.top, r.right, r.bottom)
        return True
    user32.EnumDisplayMonitors(None, None, proto(each), 0)
    return found


def wireless_screens():
    """Device names of screens connected by wireless display (Miracast)."""
    n_path, n_mode = w.UINT(), w.UINT()
    if user32.GetDisplayConfigBufferSizes(2, ctypes.byref(n_path), ctypes.byref(n_mode)):
        return set()
    paths = (ctypes.c_uint32 * 18 * n_path.value)()   # DISPLAYCONFIG_PATH_INFO, 72 bytes
    modes = (ctypes.c_uint32 * 16 * n_mode.value)()   # DISPLAYCONFIG_MODE_INFO, 64 bytes
    if user32.QueryDisplayConfig(2, ctypes.byref(n_path), paths, ctypes.byref(n_mode), modes, None):
        return set()
    names = set()
    for p in paths[:n_path.value]:
        # source: adapter (0,1), id 2; target: adapter (5,6), id 7, mode 8, technology 9
        if p[9] != 15:  # DISPLAYCONFIG_OUTPUT_TECHNOLOGY_MIRACAST
            continue
        req = (ctypes.c_uint32 * 21)(1, 84, p[0], p[1], p[2])   # GET_SOURCE_NAME
        if user32.DisplayConfigGetDeviceInfo(ctypes.byref(req)) == 0:
            names.add(bytes(req)[20:84].decode("utf-16-le").split("\0")[0])
    return names


def main_window(pid):
    hits = []
    proto = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)

    def each(hwnd, _):
        owner = w.DWORD()
        user32.GetWindowThreadProcessId(w.HWND(hwnd), ctypes.byref(owner))
        name = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(w.HWND(hwnd), name, 64)
        if owner.value == pid and name.value == "Chrome_WidgetWin_1" and user32.IsWindowVisible(w.HWND(hwnd)):
            hits.append(hwnd)
        return True
    user32.EnumWindows(proto(each), 0)
    return hits[0] if hits else None


# ---------- the app ----------

class App:
    def __init__(self, args):
        self.home = Path(args.data)
        self.home.mkdir(parents=True, exist_ok=True)
        self.args = args
        cfg_file = self.home / "remote-key.txt"
        if not cfg_file.exists():
            cfg_file.write_text(secrets.token_urlsafe(12))
        self.key = cfg_file.read_text().strip()
        host = args.host if args.host != "0.0.0.0" else lan_ip()
        self.url = f"http://{host}:{args.port}/#{self.key}"
        self.pair = {"qr": qr.encode(self.url), "url": f"http://{host}:{args.port}"}
        self.state, self.version = {"offline": True}, 0
        self.show_pair = True       # every launch, until a remote button is pressed
        self.icon = icon.png()
        self.changed = threading.Condition()
        self.browser = None
        self.tv_key = hmac.new(self.key.encode(), b"tv", hashlib.sha256).hexdigest()   # lets a TV watch, not control
        self.ask = None             # a TV waiting to be allowed: {id, code, until, ok}
        self.casting = threading.Lock()
        self.tv_log = self.home / "tv-log.txt"
        self.tv_log.write_text("")

    def tv_ask(self):
        self.ask = {"id": secrets.token_urlsafe(16), "code": f"{secrets.randbelow(10000):04}",
                    "until": time.time() + 180, "ok": None}
        return self.ask

    def tv_offer(self, sdp, level, tv_ip):
        """Connect a TV: its WebRTC offer in, the page's answer out."""
        # Browsers hide their address behind a random .local name; swap in the real one.
        name = r"\b[0-9a-f-]{36}\.local\b"
        mine = lan_ip()
        sdp = re.sub(name, mine if tv_ip.startswith("127.") else tv_ip, sdp)
        with self.casting:
            if not self.args.windowed:            # the TV sees exactly what this window shows
                self.browser.fullscreen()
            answer = self.browser.js(f"__cbtv.cast({json.dumps(sdp)}, {level})", timeout=20)
            if not self.args.windowed:            # hides Edge's "sharing this tab" strip, which shrinks the picture
                self.browser.js("document.documentElement.requestFullscreen().then(() => 1, () => 0)")
            return re.sub(name, mine, answer)

    def publish(self, state):
        with self.changed:
            if state != self.state:
                self.state = state
                self.version += 1
                self.changed.notify_all()

    def command(self, name):
        self.browser.js(f"window.__cbtv && __cbtv.cmd({json.dumps(name)})")
        time.sleep(0.05)
        self.refresh()

    def refresh(self):
        pair = json.dumps(self.pair if self.show_pair else None)
        raw = self.browser.js(
            "(() => { const t = window.__cbtv; if (!t) return JSON.stringify({elsewhere: location.protocol});"
            f"t.setPair({pair}); const s = t.state(); s.pairToggle = t.pairToggle; t.pairToggle = false;"
            "return JSON.stringify(s) })()")
        state = json.loads(raw)
        if state.pop("pairToggle", False):
            self.show_pair = not self.show_pair
        ask = self.ask
        state["tv"] = ask["code"] if ask and ask["ok"] is None and time.time() < ask["until"] else None
        self.publish(state)
        return state

    def run(self):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", self.args.port)) == 0:
                sys.exit("Cable Box is already running. Look for the MDE.tv Cable Box window in your taskbar, and close it first.")
        self.browser = b = Browser(self.home / "browser", self.args.hidden)
        b.attach()
        if self.args.hidden:
            b.fullscreen()
        server = Server((self.args.host, self.args.port), make_handler(self))
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, daemon=True).start()
        tv = []
        try:                                      # the plain web port, so the TV needs no number after the name
            web = Server((self.args.host, self.args.tv_port), make_handler(self, tv_first=True))
            web.daemon_threads = True
            threading.Thread(target=web.serve_forever, daemon=True).start()
            end = "" if self.args.tv_port == 80 else f":{self.args.tv_port}"
            tv.append(f"http://{lan_ip()}{end}")
            mdns.serve(NAME, lan_ip)
            tv.append(f"http://{NAME}{end}")
        except OSError as e:
            if not tv:
                tv.append(f"http://{lan_ip()}:{self.args.port}/tv")
            print(f"(Simple TV address unavailable: {e})", flush=True)
        # Keep the PC and its screens awake while this runs. Windows drops this when we exit.
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000003)
        print(f"\nCable Box is running.\n\nPhone remote:  {self.url}", flush=True)
        if self.args.hidden:
            print("               Scan this with your phone's camera:\n", flush=True)
            if sys.stdout.isatty():
                print(qr.text(self.pair["qr"]), flush=True)
        print(f"\nOn your TV's browser, open:  {tv[0]}", flush=True)
        if len(tv) > 1:
            print(f"Some TVs also accept:        {tv[1]}", flush=True)
        print("\nKeep this window open. " + ("Close it to stop." if self.args.hidden else
              "Close the Cable Box window to stop.") + "\n", flush=True)
        on, last_error = None, 0
        while not b.closed.wait(1):
            try:
                on = self.place(on)
                state = self.refresh()
                if state.get("elsewhere") == "chrome-error:" and time.time() - last_error > 15:
                    last_error = time.time()      # no internet: keep retrying
                    b.call("Page.navigate", {"url": URL})
            except (TimeoutError, RuntimeError, TypeError, ValueError) as e:
                self.publish({"offline": True})   # page is busy or reloading
                if self.args.debug:
                    print("retrying:", e, flush=True)
            except OSError:
                break
        print("Cable Box closed.")

    def place(self, on):
        """When the TV shows up as a screen, move there. Also after it drops and reconnects."""
        if self.args.windowed or self.args.hidden:
            return None
        now = screens()
        names = sorted(now)
        if self.args.screen:
            tv = names[self.args.screen - 1] if self.args.screen <= len(names) else None
        else:
            tv = next((n for n in names if n in wireless_screens()), None)
        spot = (tv, now[tv]) if tv else None
        if spot and spot != on:
            time.sleep(1.5)                       # let Windows finish arranging screens
            print(f"TV connected ({tv}). Moving Cable Box there.", flush=True)
            self.browser.move_to(now[tv])
        elif on and not spot:
            print("TV disconnected. Reconnect with Windows + K.", flush=True)
        return spot


def lan_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))           # picks the route; sends nothing
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


# ---------- the phone remote ----------

class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):   # phones drop connections all the time
            super().handle_error(request, client_address)


def make_handler(app, tv_first=False):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def reply(self, code, body=b"", kind="text/plain", **headers):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            for k, v in headers.items():
                self.send_header(k.replace("_", "-"), v)
            self.end_headers()
            self.wfile.write(body)

        def same_key(self, key):
            return hmac.compare_digest(key.encode(), app.key.encode())

        def cookie(self, name):
            c = SimpleCookie(self.headers.get("Cookie", "")).get(name)
            return c.value if c else ""

        def paired(self):
            return self.same_key(self.cookie("cablebox"))

        def tv_allowed(self):
            return hmac.compare_digest(self.cookie("cablebox-tv").encode(), app.tv_key.encode())

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/tv" or (path == "/" and tv_first):
                return self.reply(200, (HERE / "tv.html").read_bytes(), "text/html; charset=utf-8",
                                  Cache_Control="no-store")
            if path == "/":
                return self.reply(200, (HERE / "remote.html").read_bytes(), "text/html; charset=utf-8",
                                  Cache_Control="no-store")
            if path == "/icon.png":
                return self.reply(200, app.icon, "image/png")
            if path in FONTS:
                return self.font(FONTS[path])
            if path != "/state":
                return self.reply(404)
            if not self.paired():
                return self.reply(401)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            seen = -1
            try:
                while True:
                    with app.changed:
                        app.changed.wait_for(lambda: app.version != seen, timeout=10)
                        fresh, seen, state = app.version != seen, app.version, app.state
                    out = f"data: {json.dumps(state)}\n\n" if fresh else ": still here\n\n"
                    self.wfile.write(out.encode())
                    self.wfile.flush()
            except OSError:
                pass

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if size > (100_000 if self.path == "/tv/offer" else 200) or self.headers.get("Content-Type") != "application/json":
                self.close_connection = True
                return self.reply(400)
            try:
                value = json.loads(self.rfile.read(size))
            except ValueError:
                return self.reply(400)
            if not isinstance(value, str):
                return self.reply(400)
            if self.path.startswith("/tv/"):
                return self.tv(self.path[4:], value)
            if self.path == "/pair":
                if not self.same_key(value):
                    time.sleep(1)
                    return self.reply(401)
                return self.reply(204, Set_Cookie=f"cablebox={app.key}; HttpOnly; SameSite=Strict; "
                                                  "Path=/; Max-Age=31536000")
            if self.path != "/press" or not self.paired():
                return self.reply(401)
            verb, _, code = value.partition(":")
            if verb in ("tv-allow", "tv-deny"):
                ask = app.ask
                if not ask or ask["code"] != code or time.time() > ask["until"]:
                    return self.reply(410)
                ask["ok"] = verb == "tv-allow"
                return self.reply(204)
            if value not in COMMANDS:
                return self.reply(400)
            app.show_pair = False
            try:
                app.command(value)
            except (TimeoutError, RuntimeError, OSError, TypeError, ValueError):
                return self.reply(503)
            self.reply(204)

        def tv(self, step, value):
            """The TV's browser: ask once to be allowed from the phone, then connect to the picture."""
            if step == "ask":
                if self.tv_allowed():
                    return self.reply(204)
                ask = app.tv_ask()
                return self.reply(200, json.dumps({"id": ask["id"], "code": ask["code"]}).encode(), "application/json")
            if step == "wait":
                ask = app.ask
                if not ask or not hmac.compare_digest(ask["id"].encode(), value.encode()) or time.time() > ask["until"]:
                    return self.reply(410)
                if ask["ok"] is None:
                    return self.reply(202)
                app.ask = None
                if not ask["ok"]:
                    return self.reply(403)
                return self.reply(204, Set_Cookie=f"cablebox-tv={app.tv_key}; HttpOnly; SameSite=Strict; "
                                                  "Path=/; Max-Age=31536000")
            if step not in ("offer", "stats"):
                return self.reply(404)
            if not self.tv_allowed():
                return self.reply(401)
            if step == "stats":                   # how well the TV is keeping up, for troubleshooting
                if app.tv_log.stat().st_size < 1_000_000:
                    with app.tv_log.open("a", encoding="ascii", errors="replace") as f:
                        f.write(f"{time.strftime('%H:%M:%S')} {re.sub('[^ -~]', '?', value)}\n")
                return self.reply(204)
            level, _, sdp = value.partition("\n")
            if level not in ("0", "1", "2"):
                return self.reply(401)            # a page from an older version: makes it reload
            try:
                answer = app.tv_offer(sdp, int(level), self.client_address[0])
            except (TimeoutError, RuntimeError, OSError, TypeError, ValueError) as e:
                print("The TV could not connect:", e, flush=True)
                return self.reply(503)
            self.reply(200, json.dumps(answer).encode(), "application/json")

        def font(self, name):
            """MDE.tv's own lettering, fetched once from its CDN and kept on this PC."""
            f = app.home / name
            if not f.exists():
                try:
                    req = urllib.request.Request(f"https://cdn.mde.tv/fonts/{name}",
                                                 headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=10) as r:
                        f.write_bytes(r.read(5_000_000))
                except OSError:
                    return self.reply(404)
            self.reply(200, f.read_bytes(), "font/ttf", Cache_Control="max-age=31536000")

    return Handler


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8780)
    ap.add_argument("--tv-port", type=int, default=80, help="the web address the TV's browser opens")
    ap.add_argument("--screen", type=int, help="use this screen number instead of detecting wireless display")
    ap.add_argument("--hidden", action="store_true", help="no window on the PC; watch in the TV's browser")
    ap.add_argument("--windowed", action="store_true", help="never move or fill a screen")
    ap.add_argument("--data", default=str(Path.home() / ".mde-cablebox"))
    ap.add_argument("--debug", action="store_true")
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    try:
        App(ap.parse_args()).run()
    except KeyboardInterrupt:
        pass
