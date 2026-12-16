---
title: Stream real-time logs with Socket.IO
slug: /develop/tutorials/execution-flow/stream-logs-with-socketio
description: Mount a python-socketio ASGI server inside st.App to stream live backend logs into Streamlit and send bidirectional commands back to connected workers.
keywords: Socket.IO, python-socketio, WebSocket, ASGI, st.App, Starlette, Mount, real-time logs, streaming, st.fragment, bidirectional, lifespan
---

# Stream real-time logs with Socket.IO

When a background service or distributed worker emits real-time events over [Socket.IO](https://socket.io/), you can stream those events straight into a Streamlit app — and send commands back — without running a separate web server or reverse proxy. Because Streamlit runs on Starlette and Uvicorn, [`st.App`](/develop/api-reference/server/st.app) lets you mount a [`python-socketio`](https://python-socketio.readthedocs.io/) ASGI server directly alongside your Streamlit UI on the same port.

This pattern is especially useful for:

- **Live telemetry and log tailing:** Streaming events from distributed ETL jobs, ML training runs, or IoT/robotics workers directly into a monitoring dashboard without persisting every line to a database first.
- **Bidirectional control panels:** Sending live commands (such as ping, pause, checkpoint, or config updates) from Streamlit buttons back to connected background workers.
- **Integrating with an existing Socket.IO ecosystem:** Sharing rooms, namespaces, and automatic reconnection with existing Python, Node.js, browser, or mobile Socket.IO clients.

If your app only needs to poll a database or API on a timer, or stream a single Python generator or LLM response, plain [`@st.fragment(run_every=...)`](/develop/tutorials/execution-flow/start-and-stop-fragment-auto-reruns) or [`st.write_stream`](/develop/api-reference/write-magic/st.write_stream) is simpler and doesn't require `st.App` or Socket.IO.

This tutorial builds a live log dashboard where external `python-socketio` workers stream structured logs over WebSockets into Streamlit, and clicking **Ping workers** in the Streamlit UI emits a Socket.IO command back to every connected worker.

## Applied concepts

- Mount a `python-socketio` ASGI server (`socketio.AsyncServer` + `socketio.ASGIApp`) at `/socket.io` using [`st.App`](/develop/api-reference/server/st.app) and Starlette's `Mount`.
- Share state safely between Socket.IO event handlers and Streamlit reruns using a thread-safe module (`threading.Lock` + bounded `collections.deque`) instead of accessing `st.session_state` from background callbacks.
- Capture the ASGI event loop in `st.App(..., lifespan=...)` so Streamlit button clicks can emit bidirectional Socket.IO events via `asyncio.run_coroutine_threadsafe`.
- Render live-updating KPIs and logs without full-page reruns using [`@st.fragment(run_every=...)`](/develop/api-reference/execution-flow/st.fragment), [`st.grid`](/develop/api-reference/layout/st.grid), and [`st.dataframe`](/develop/api-reference/data/st.dataframe).

## Prerequisites

- This tutorial requires the following Python packages:

  ```text
  streamlit>=1.68.0
  python-socketio[client]
  websocket-client
  ```

  Installing `websocket-client` enables native WebSocket transport for `socketio.Client` in the sample backend worker.

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [fragments](/develop/concepts/architecture/fragments) and [`st.App`](/develop/api-reference/server/st.app).

## Summary

You'll organize the app into three small files plus a standalone worker script:

- `shared.py` — defines the `socketio.AsyncServer` instance, event handlers, and a thread-safe `LogHub` shared by both the ASGI server and Streamlit script.
- `asgi_app.py` — mounts `socketio.ASGIApp` at `/socket.io` inside `st.App` and registers the ASGI event loop in `lifespan`.
- `streamlit_app.py` — renders the live log table, KPI cards, level filters, pause/resume toggle, and **Ping workers** button.
- `worker.py` — a standalone `python-socketio` client that streams sample logs to `/socket.io` and responds to `"ping"` commands from the Streamlit UI.

<Collapse title="Complete code" expanded={false}>

`shared.py`:

```python
import asyncio
from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import threading

import socketio

# Restrict cors_allowed_origins to trusted origins in production.
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")


@dataclass(frozen=True)
class LogEntry:
    timestamp: str
    level: str
    source: str
    message: str


class LogHub:
    """Thread-safe bridge between Socket.IO event handlers and Streamlit reruns."""

    def __init__(self, maxlen: int = 200) -> None:
        self._lock = threading.Lock()
        self._logs: deque[LogEntry] = deque(maxlen=maxlen)
        self._clients: dict[str, str] = {}
        self._loop: asyncio.AbstractEventLoop | None = None

    def set_loop(self, loop: asyncio.AbstractEventLoop | None) -> None:
        with self._lock:
            self._loop = loop

    def add_client(self, sid: str, name: str) -> None:
        with self._lock:
            self._clients[sid] = name

    def remove_client(self, sid: str) -> str | None:
        with self._lock:
            return self._clients.pop(sid, None)

    def client_names(self) -> list[str]:
        with self._lock:
            return list(self._clients.values())

    def append_log(self, level: str, source: str, message: str) -> LogEntry:
        entry = LogEntry(
            timestamp=datetime.now(timezone.utc).strftime("%H:%M:%S"),
            level=level.upper(),
            source=source,
            message=message,
        )
        with self._lock:
            self._logs.append(entry)
        return entry

    def get_logs(self) -> list[dict[str, str]]:
        with self._lock:
            return [asdict(entry) for entry in reversed(self._logs)]

    def clear_logs(self) -> None:
        with self._lock:
            self._logs.clear()

    def send_command(
        self, action: str, payload: dict[str, object] | None = None
    ) -> bool:
        """Emit a Socket.IO command from a Streamlit thread onto the ASGI event loop."""
        with self._lock:
            loop = self._loop
        if loop is None or loop.is_closed():
            return False
        future = asyncio.run_coroutine_threadsafe(
            sio.emit(
                "command", {**(payload or {}), "action": action}, room="workers"
            ),
            loop,
        )
        future.result(timeout=5)
        return True


hub = LogHub()


@sio.event
async def connect(sid, environ, auth):
    if (auth or {}).get("role") == "viewer":
        await sio.enter_room(sid, "viewers")
        return
    await sio.enter_room(sid, "workers")
    name = (auth or {}).get("name", f"worker-{sid[:6]}")
    hub.add_client(sid, name)
    entry = hub.append_log("INFO", name, "Connected to Socket.IO server")
    await sio.emit("log_event", asdict(entry), room="viewers")


@sio.event
async def disconnect(sid):
    name = hub.remove_client(sid)
    if name is None:
        return
    entry = hub.append_log("INFO", name, "Disconnected from Socket.IO server")
    await sio.emit("log_event", asdict(entry), room="viewers")


@sio.on("log")
async def on_log(sid, data):
    level = str(data.get("level", "INFO"))
    source = str(data.get("source", f"worker-{sid[:6]}"))
    message = str(data.get("message", ""))
    entry = hub.append_log(level, source, message)
    await sio.emit("log_event", asdict(entry), room="viewers")
    await sio.emit(
        "log_ack",
        {"timestamp": entry.timestamp, "message": entry.message},
        to=sid,
    )
```

`asgi_app.py`:

```python
import asyncio
from contextlib import asynccontextmanager

import socketio
import streamlit as st
from starlette.routing import Mount

from shared import hub, sio

# Starlette's Mount("/socket.io", ...) strips the "/socket.io" prefix before
# forwarding requests, so socketio_path must be "" here.
sio_app = socketio.ASGIApp(sio, socketio_path="")


@asynccontextmanager
async def lifespan(app):
    hub.set_loop(asyncio.get_running_loop())
    try:
        yield
    finally:
        hub.set_loop(None)


app = st.App(
    "streamlit_app.py",
    routes=[Mount("/socket.io", app=sio_app)],
    lifespan=lifespan,
)

if __name__ == "__main__":
    app.run()
```

`streamlit_app.py`:

```python
import streamlit as st

from shared import hub

st.set_page_config(page_title="Socket.IO Log Streamer", layout="wide")
st.title("Socket.IO Log Streamer", anchor=False)
st.caption("Live backend logs streamed over `python-socketio` mounted on `st.App`.")

with st.container(horizontal=True, vertical_alignment="center"):
    selected_levels = st.pills(
        "Log levels",
        ["INFO", "WARNING", "ERROR"],
        default=["INFO", "WARNING", "ERROR"],
        selection_mode="multi",
        label_visibility="collapsed",
    )
    live_updates = st.toggle("Live updates", value=True)
    if st.button("Ping workers", icon=":material/send:", type="primary"):
        if hub.send_command("ping", {"source": "streamlit"}):
            st.toast("Sent ping command to connected workers.")
        else:
            st.warning(
                "Socket.IO server loop is not active. Launch via `asgi_app.py`."
            )
    if st.button("Clear logs", icon=":material/delete:", type="tertiary"):
        hub.clear_logs()


run_every = "1s" if live_updates else None


@st.fragment(run_every=run_every)
def live_log_panel():
    workers = hub.client_names()
    all_logs = hub.get_logs()
    error_count = sum(1 for entry in all_logs if entry["level"] == "ERROR")

    with st.grid(3):
        st.metric("Connected workers", len(workers), border=True)
        st.metric("Buffered logs", len(all_logs), border=True)
        st.metric("Errors", error_count, border=True)

    if workers:
        st.caption(f"Active workers: {', '.join(workers)}")

    active_levels = set(selected_levels or [])
    filtered = [entry for entry in all_logs if entry["level"] in active_levels]

    if not filtered:
        st.info(
            "No matching logs yet. Start a backend worker in another terminal with "
            "`python worker.py` to stream events."
        )
        return

    st.dataframe(
        filtered,
        hide_index=True,
        width="stretch",
        height=360,
        key="log_table",
        column_config={
            "timestamp": st.column_config.TextColumn("Time (UTC)", width="small"),
            "level": st.column_config.TextColumn("Level", width="small"),
            "source": st.column_config.TextColumn("Source", width="small"),
            "message": st.column_config.TextColumn("Message", width="large"),
        },
    )


live_log_panel()
```

`worker.py`:

```python
import random
import sys
import time

import socketio

SERVER_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
WORKER_NAME = sys.argv[2] if len(sys.argv) > 2 else "worker-1"

SAMPLE_EVENTS = [
    ("INFO", "Fetched batch of 250 records from upstream queue"),
    ("INFO", "Completed feature transform in 42ms"),
    ("WARNING", "Retry 1/3 after transient upstream timeout"),
    ("ERROR", "Failed to parse payload for job #4821"),
]

sio = socketio.Client()


@sio.on("command")
def on_command(data):
    action = data.get("action")
    print(f"[{WORKER_NAME}] Received command: {data}", flush=True)
    if action == "ping":
        sio.emit(
            "log",
            {
                "level": "INFO",
                "source": WORKER_NAME,
                "message": "Pong! Worker is healthy and connected.",
            },
        )


@sio.on("log_ack")
def on_log_ack(data):
    print(
        f"[{WORKER_NAME}] Server acknowledged log at {data['timestamp']}",
        flush=True,
    )


sio.connect(SERVER_URL, auth={"name": WORKER_NAME}, transports=["websocket"])
print(f"[{WORKER_NAME}] Connected to {SERVER_URL} via {sio.transport()}", flush=True)

try:
    while True:
        level, message = random.choice(SAMPLE_EVENTS)
        sio.emit("log", {"level": level, "source": WORKER_NAME, "message": message})
        time.sleep(1.5)
except KeyboardInterrupt:
    pass
finally:
    sio.disconnect()
```

</Collapse>

## Build the app

### 1. Create a shared, thread-safe log hub

Keep your Socket.IO server and shared log buffer in a separate `shared.py` module so both `asgi_app.py` and `streamlit_app.py` import the same module without importing the ASGI wrapper back into the Streamlit script.

<Important>

Socket.IO event handlers (`connect`, `disconnect`, `on_log`) execute on the ASGI event loop — outside any Streamlit script run — so they have no `ScriptRunContext` and must not read or write `st.session_state`. Instead, write incoming events into a thread-safe shared structure (such as a `threading.Lock`-guarded `deque`) and let your Streamlit fragment read from it.

</Important>

1. In `your-repository`, create `shared.py` with the `socketio.AsyncServer`, `LogHub`, and Socket.IO event handlers:

   ```python
   import asyncio
   from collections import deque
   from dataclasses import asdict, dataclass
   from datetime import datetime, timezone
   import threading

   import socketio

   # Restrict cors_allowed_origins to trusted origins in production.
   sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")


   @dataclass(frozen=True)
   class LogEntry:
       timestamp: str
       level: str
       source: str
       message: str


   class LogHub:
       """Thread-safe bridge between Socket.IO event handlers and Streamlit reruns."""

       def __init__(self, maxlen: int = 200) -> None:
           self._lock = threading.Lock()
           self._logs: deque[LogEntry] = deque(maxlen=maxlen)
           self._clients: dict[str, str] = {}
           self._loop: asyncio.AbstractEventLoop | None = None

       def set_loop(self, loop: asyncio.AbstractEventLoop | None) -> None:
           with self._lock:
               self._loop = loop

       def add_client(self, sid: str, name: str) -> None:
           with self._lock:
               self._clients[sid] = name

       def remove_client(self, sid: str) -> str | None:
           with self._lock:
               return self._clients.pop(sid, None)

       def client_names(self) -> list[str]:
           with self._lock:
               return list(self._clients.values())

       def append_log(self, level: str, source: str, message: str) -> LogEntry:
           entry = LogEntry(
               timestamp=datetime.now(timezone.utc).strftime("%H:%M:%S"),
               level=level.upper(),
               source=source,
               message=message,
           )
           with self._lock:
               self._logs.append(entry)
           return entry

       def get_logs(self) -> list[dict[str, str]]:
           with self._lock:
               return [asdict(entry) for entry in reversed(self._logs)]

       def clear_logs(self) -> None:
           with self._lock:
               self._logs.clear()

       def send_command(
           self, action: str, payload: dict[str, object] | None = None
       ) -> bool:
           """Emit a Socket.IO command from a Streamlit thread onto the ASGI event loop."""
           with self._lock:
               loop = self._loop
           if loop is None or loop.is_closed():
               return False
           future = asyncio.run_coroutine_threadsafe(
               sio.emit(
                   "command", {**(payload or {}), "action": action}, room="workers"
               ),
               loop,
           )
           future.result(timeout=5)
           return True


   hub = LogHub()


   @sio.event
   async def connect(sid, environ, auth):
       if (auth or {}).get("role") == "viewer":
           await sio.enter_room(sid, "viewers")
           return
       await sio.enter_room(sid, "workers")
       name = (auth or {}).get("name", f"worker-{sid[:6]}")
       hub.add_client(sid, name)
       entry = hub.append_log("INFO", name, "Connected to Socket.IO server")
       await sio.emit("log_event", asdict(entry), room="viewers")


   @sio.event
   async def disconnect(sid):
       name = hub.remove_client(sid)
       if name is None:
           return
       entry = hub.append_log("INFO", name, "Disconnected from Socket.IO server")
       await sio.emit("log_event", asdict(entry), room="viewers")


   @sio.on("log")
   async def on_log(sid, data):
       level = str(data.get("level", "INFO"))
       source = str(data.get("source", f"worker-{sid[:6]}"))
       message = str(data.get("message", ""))
       entry = hub.append_log(level, source, message)
       await sio.emit("log_event", asdict(entry), room="viewers")
       await sio.emit(
           "log_ack",
           {"timestamp": entry.timestamp, "message": entry.message},
           to=sid,
       )
   ```

   Notice how `send_command` uses `asyncio.run_coroutine_threadsafe(sio.emit(...), loop)`: Streamlit runs each user script in a worker thread, while `socketio.AsyncServer` lives on Uvicorn's ASGI event loop. Scheduling `sio.emit` onto that loop keeps bidirectional calls thread-safe.

### 2. Mount Socket.IO inside `st.App`

Next, wrap `sio` in `socketio.ASGIApp` and mount it at `/socket.io` using `st.App`.

1. Create `asgi_app.py`:

   ```python
   import asyncio
   from contextlib import asynccontextmanager

   import socketio
   import streamlit as st
   from starlette.routing import Mount

   from shared import hub, sio

   # Starlette's Mount("/socket.io", ...) strips the "/socket.io" prefix before
   # forwarding requests, so socketio_path must be "" here.
   sio_app = socketio.ASGIApp(sio, socketio_path="")


   @asynccontextmanager
   async def lifespan(app):
       hub.set_loop(asyncio.get_running_loop())
       try:
           yield
       finally:
           hub.set_loop(None)


   app = st.App(
       "streamlit_app.py",
       routes=[Mount("/socket.io", app=sio_app)],
       lifespan=lifespan,
   )

   if __name__ == "__main__":
       app.run()
   ```

   Passing `socketio_path=""` is important: Starlette's `Mount("/socket.io", ...)` strips `/socket.io` from each incoming request path before passing it to `sio_app`. Leaving the default `socketio_path="socket.io"` would make `sio_app` look for `/socket.io/socket.io` and return `404`.

   The `lifespan` hook runs once when the ASGI server starts and captures the running event loop so `hub.send_command(...)` can emit events from Streamlit threads.

### 3. Build the live Streamlit dashboard

Now create `streamlit_app.py` to display incoming logs inside an auto-refreshing fragment while keeping your filters and command buttons responsive.

1. Create `streamlit_app.py`:

   ```python
   import streamlit as st

   from shared import hub

   st.set_page_config(page_title="Socket.IO Log Streamer", layout="wide")
   st.title("Socket.IO Log Streamer", anchor=False)
   st.caption("Live backend logs streamed over `python-socketio` mounted on `st.App`.")

   with st.container(horizontal=True, vertical_alignment="center"):
       selected_levels = st.pills(
           "Log levels",
           ["INFO", "WARNING", "ERROR"],
           default=["INFO", "WARNING", "ERROR"],
           selection_mode="multi",
           label_visibility="collapsed",
       )
       live_updates = st.toggle("Live updates", value=True)
       if st.button("Ping workers", icon=":material/send:", type="primary"):
           if hub.send_command("ping", {"source": "streamlit"}):
               st.toast("Sent ping command to connected workers.")
           else:
               st.warning(
                   "Socket.IO server loop is not active. Launch via `asgi_app.py`."
               )
       if st.button("Clear logs", icon=":material/delete:", type="tertiary"):
           hub.clear_logs()


   run_every = "1s" if live_updates else None


   @st.fragment(run_every=run_every)
   def live_log_panel():
       workers = hub.client_names()
       all_logs = hub.get_logs()
       error_count = sum(1 for entry in all_logs if entry["level"] == "ERROR")

       with st.grid(3):
           st.metric("Connected workers", len(workers), border=True)
           st.metric("Buffered logs", len(all_logs), border=True)
           st.metric("Errors", error_count, border=True)

       if workers:
           st.caption(f"Active workers: {', '.join(workers)}")

       active_levels = set(selected_levels or [])
       filtered = [entry for entry in all_logs if entry["level"] in active_levels]

       if not filtered:
           st.info(
               "No matching logs yet. Start a backend worker in another terminal with "
               "`python worker.py` to stream events."
           )
           return

       st.dataframe(
           filtered,
           hide_index=True,
           width="stretch",
           height=360,
           key="log_table",
           column_config={
               "timestamp": st.column_config.TextColumn("Time (UTC)", width="small"),
               "level": st.column_config.TextColumn("Level", width="small"),
               "source": st.column_config.TextColumn("Source", width="small"),
               "message": st.column_config.TextColumn("Message", width="large"),
           },
       )


   live_log_panel()
   ```

   Because `live_log_panel` reads directly from the in-memory `hub`, each 1-second fragment refresh is instantaneous and only reruns the KPI grid and log table without disturbing your filter toolbar.

### 4. Create a sample backend worker

Create `worker.py` to simulate a backend service emitting logs over Socket.IO and reacting to commands sent from Streamlit.

1. Create `worker.py`:

   ```python
   import random
   import sys
   import time

   import socketio

   SERVER_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
   WORKER_NAME = sys.argv[2] if len(sys.argv) > 2 else "worker-1"

   SAMPLE_EVENTS = [
       ("INFO", "Fetched batch of 250 records from upstream queue"),
       ("INFO", "Completed feature transform in 42ms"),
       ("WARNING", "Retry 1/3 after transient upstream timeout"),
       ("ERROR", "Failed to parse payload for job #4821"),
   ]

   sio = socketio.Client()


   @sio.on("command")
   def on_command(data):
       action = data.get("action")
       print(f"[{WORKER_NAME}] Received command: {data}", flush=True)
       if action == "ping":
           sio.emit(
               "log",
               {
                   "level": "INFO",
                   "source": WORKER_NAME,
                   "message": "Pong! Worker is healthy and connected.",
               },
           )


   @sio.on("log_ack")
   def on_log_ack(data):
       print(
           f"[{WORKER_NAME}] Server acknowledged log at {data['timestamp']}",
           flush=True,
       )


   sio.connect(SERVER_URL, auth={"name": WORKER_NAME}, transports=["websocket"])
   print(f"[{WORKER_NAME}] Connected to {SERVER_URL} via {sio.transport()}", flush=True)

   try:
       while True:
           level, message = random.choice(SAMPLE_EVENTS)
           sio.emit("log", {"level": level, "source": WORKER_NAME, "message": message})
           time.sleep(1.5)
   except KeyboardInterrupt:
       pass
   finally:
       sio.disconnect()
   ```

### 5. Run and test end-to-end

1. Start the Streamlit + Socket.IO server from `your-repository`:

   ```bash
   streamlit run asgi_app.py
   ```

   You can also launch the same app directly with `python asgi_app.py` (via `app.run()`) or `uvicorn asgi_app:app --port 8501`.

1. In a second terminal, start a worker:

   ```bash
   python worker.py
   ```

   Watch **Connected workers** jump to `1` and new log rows stream into the table every second.

1. Click **Ping workers** in the Streamlit toolbar. Your worker terminal prints `Received command: {'action': 'ping', 'source': 'streamlit'}` and immediately emits a `Pong! Worker is healthy and connected.` log back into the Streamlit table.

1. Try filtering to **ERROR** only, toggling **Live updates** off to freeze the table while inspecting rows, or starting a second worker in a third terminal:

   ```bash
   python worker.py http://localhost:8501 worker-2
   ```

## Optional: Push events directly to the browser (no polling)

In the walkthrough above, the browser reads new logs through Streamlit's `@st.fragment(run_every="1s")` loop — ideal when you want pure-Python native widgets like `st.dataframe` and `st.metric`.

Because `asgi_app.py` mounts `/socket.io` on the **same origin and port** as your Streamlit app, you can also subscribe to `"log_event"` broadcasts directly from the browser using an inline [`st.components.v2.component`](/develop/api-reference/custom-components/st.components.v2.component). Register `_LIVE_LOG_VIEWER` once at module level in `streamlit_app.py`, and call it below `live_log_panel()` (or replace `live_log_panel()` and remove the `live_updates` toggle if you only want direct browser push). New log lines appear in milliseconds with **zero Streamlit reruns** and no extra CORS setup:

```python
import streamlit as st

from shared import hub

_LIVE_LOG_VIEWER = st.components.v2.component(
    "socketio_live_log_viewer",
    html="""
<div class="log-shell">
  <div id="status" class="status">Connecting to /socket.io...</div>
  <div id="entries" class="entries"></div>
</div>
""",
    css="""
.log-shell {
  border: 1px solid var(--st-border-color);
  border-radius: var(--st-base-radius);
  background: var(--st-secondary-background-color);
  color: var(--st-text-color);
  font-family: var(--st-code-font);
  font-size: var(--st-code-font-size);
  padding: 0.75rem;
}
.status {
  opacity: 0.75;
  margin-bottom: 0.5rem;
}
.entries {
  max-height: 320px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}
.row {
  white-space: pre-wrap;
  word-break: break-word;
}
""",
    js="""
import { io } from "https://cdn.socket.io/4.8.1/socket.io.esm.min.js";

const instances = new WeakMap();

export default function (component) {
  const { data, parentElement } = component;
  const statusEl = parentElement.querySelector("#status");
  const entriesEl = parentElement.querySelector("#entries");
  if (!statusEl || !entriesEl) return;

  let state = instances.get(parentElement);

  const render = () => {
    entriesEl.replaceChildren();
    for (const entry of state.logs) {
      if (!state.levels.has(entry.level)) continue;
      const row = document.createElement("div");
      row.className = "row";
      row.textContent = `[${entry.timestamp}] ${entry.level.padEnd(7)} ${entry.source}: ${entry.message}`;
      entriesEl.appendChild(row);
    }
  };

  if (!state) {
    // Connect directly to the same-origin /socket.io endpoint mounted on st.App.
    const socket = io({
      path: "/socket.io",
      transports: ["websocket"],
      auth: { name: "browser", role: "viewer" },
    });
    state = {
      socket,
      logs: [...(data?.initial_logs ?? [])],
      levels: new Set(data?.levels ?? ["INFO", "WARNING", "ERROR"]),
    };
    instances.set(parentElement, state);

    socket.on("connect", () => {
      statusEl.textContent = "Connected directly to /socket.io (live push)";
    });
    socket.on("disconnect", () => {
      statusEl.textContent = "Disconnected — reconnecting...";
    });
    socket.on("log_event", (entry) => {
      state.logs.unshift(entry);
      if (state.logs.length > 200) state.logs.pop();
      render();
    });
  } else {
    state.levels = new Set(data?.levels ?? ["INFO", "WARNING", "ERROR"]);
    if (data?.initial_logs?.length === 0) state.logs = [];
  }

  render();

  return () => {
    state.socket.disconnect();
    instances.delete(parentElement);
  };
}
""",
)

_LIVE_LOG_VIEWER(
    key="live_log_viewer",
    data={
        "initial_logs": hub.get_logs(),
        "levels": list(selected_levels or []),
    },
)
```

Key details in this component:

- **One socket per mounted instance:** Storing the socket in a `WeakMap` keyed by `parentElement` lets Streamlit reruns update `data.levels` and re-filter the view without opening duplicate connections, while the returned cleanup function disconnects on unmount.
- **Room isolation:** Passing `auth: { role: "viewer" }` puts browser tabs in the `"viewers"` room (receiving `"log_event"` broadcasts without inflating **Connected workers**) while `"command"` events target only the `"workers"` room.
- **Theme integration:** Using Streamlit's `--st-*` CSS custom properties keeps the log panel matched to light, dark, and custom themes automatically.

<Note>

The inline example imports `socket.io-client` from the official Socket.IO CDN for brevity. For offline or strict-CSP environments, bundle `socket.io-client` in a [packaged custom component](/develop/tutorials/custom-components) instead.

</Note>

## Connect to an external Socket.IO server

If your backend already hosts its own Socket.IO server and Streamlit should act only as a Socket.IO client, use the same thread-safe buffer pattern inside [`@st.cache_resource`](/develop/api-reference/caching-and-state/st.cache_resource) with an `on_release` cleanup callback:

```python
from collections import deque
import threading

import socketio
import streamlit as st


class ExternalLogFeed:
    def __init__(self, url: str) -> None:
        self._lock = threading.Lock()
        self._logs: deque[dict[str, str]] = deque(maxlen=200)
        self.sio = socketio.Client()

        @self.sio.on("log")
        def on_log(data):
            with self._lock:
                self._logs.append(data)

        self.sio.connect(url, transports=["websocket"])

    def get_logs(self) -> list[dict[str, str]]:
        with self._lock:
            return list(reversed(self._logs))

    def close(self) -> None:
        if self.sio.connected:
            self.sio.disconnect()


@st.cache_resource(on_release=lambda feed: feed.close())
def get_log_feed(url: str) -> ExternalLogFeed:
    return ExternalLogFeed(url)


feed = get_log_feed("http://localhost:5000")


@st.fragment(run_every="1s")
def show_logs():
    st.dataframe(
        feed.get_logs(), hide_index=True, width="stretch", key="external_log_table"
    )


show_logs()
```

Pass `scope="session"` to `@st.cache_resource` if each browser user should maintain an independent Socket.IO connection (for example, with user-specific auth tokens). When the session ends, `on_release` disconnects the client cleanly.

## Production considerations

- **Authenticate and restrict CORS:** Replace `cors_allowed_origins="*"` with your allowed origin list, and validate tokens in `connect(sid, environ, auth)` (returning `False` or raising `socketio.exceptions.ConnectionRefusedError` for unauthorized clients).
- **Scaling across multiple workers:** An in-memory `LogHub` lives inside a single Python process. If you run multiple Uvicorn workers, configure a message queue such as `socketio.AsyncRedisManager` on `socketio.AsyncServer` and back your log buffer with Redis or another shared store.
- **Avoid reserved Streamlit paths:** Keep custom routes and mounts away from Streamlit's reserved prefixes (`/_stcore/`, `/media/`, `/component/`, `/static/`).
