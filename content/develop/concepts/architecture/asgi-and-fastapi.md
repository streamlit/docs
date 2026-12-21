---
title: ASGI and FastAPI integration
slug: /develop/concepts/architecture/asgi-and-fastapi
description: Use st.App to mount Streamlit inside an existing FastAPI or Starlette service, mount FastAPI or other ASGI apps inside Streamlit, add custom REST and webhook routes, attach ASGI middleware, configure error monitoring, and run with Uvicorn.
keywords: st.App, ASGI, FastAPI, Starlette, Uvicorn, mount Streamlit in FastAPI, mount FastAPI in Streamlit, custom routes, webhooks, REST API, middleware, lifespan, on_script_error, Sentry, programmatic secrets
---

# ASGI and FastAPI integration

Streamlit's server is built on [Starlette](https://www.starlette.io/) and runs on [Uvicorn](https://www.uvicorn.org/). With [`st.App`](/develop/api-reference/server/st.app), your Streamlit app is a standard ASGI application — and mounting works in **both directions**:

- **Mount Streamlit inside an existing FastAPI or Starlette service** when your API owns `/` and Streamlit runs at a subpath (such as `/dashboard`).
- **Mount a FastAPI or other ASGI app inside `st.App`** when Streamlit owns `/` and you want a typed REST API, OpenAPI docs, or another ASGI service at a subpath (such as `/api` or `/socket.io`).
- **Extend `st.App` directly** with Starlette `Route` handlers (REST endpoints, webhooks, health checks) and **ASGI middleware** without setting up a reverse proxy.
- **Configure programmatically** with `lifespan` hooks, `secrets`, `on_script_error` monitoring (such as Sentry), and self-contained `app.run()` launchers.

## Mount Streamlit inside an existing FastAPI app

Install FastAPI (`pip install fastapi`; Uvicorn is already included with Streamlit) if it is not already in your environment. When an existing FastAPI service already owns the root URL, database pools, or API routes, mount Streamlit at a subpath (such as `/dashboard`) and pass `streamlit_app.lifespan()` to FastAPI so Streamlit's runtime starts and shuts down cleanly with the parent app:

```python
# main.py
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
import streamlit as st

streamlit_app = st.App(Path(__file__).with_name("dashboard.py"))


@asynccontextmanager
async def combined_lifespan(app: FastAPI):
    # Initialize shared resources (for example, database pools) here
    async with streamlit_app.lifespan()(app):
        yield


fastapi_app = FastAPI(lifespan=combined_lifespan)


@fastapi_app.get("/api/health")
async def health():
    return {"status": "ok"}


fastapi_app.mount("/dashboard", streamlit_app)
```

Start the combined service with Uvicorn:

```bash
uvicorn main:fastapi_app --host 0.0.0.0 --port 8000
```

Your FastAPI endpoints are available at `http://localhost:8000/api/health` and your Streamlit app is served at `http://localhost:8000/dashboard/`.

If you want everything in one file, pass a zero-argument function to `st.App` instead of a script path, like you would for `st.Page`. Streamlit calls the function on every full app rerun. Streamlit doesn't watch the source file for changes when you use a callable, so restart the process or use `uvicorn main:fastapi_app --reload` after you edit it. For other differences, see [`st.App`](/develop/api-reference/server/st.app).

<Important>

If you do not need custom startup logic of your own, you can pass `streamlit_app.lifespan()` directly: `fastapi_app = FastAPI(lifespan=streamlit_app.lifespan())`. Wiring `streamlit_app.lifespan()` into the parent app ensures eager runtime startup at server boot, clean ASGI shutdown, and execution of any custom `st.App(..., lifespan=...)` hooks. If omitted, Streamlit falls back to lazily auto-starting the runtime on the first request (shutting down via `atexit`) and skips custom `st.App` lifespan hooks.

</Important>

### Share business logic cleanly between FastAPI and Streamlit

Place shared queries, Pydantic models, and service functions in a separate Python module (for example, `services.py`) imported by both `main.py` and `dashboard.py`. Avoid importing `main.py` back into `dashboard.py`, which would create a circular import during script reruns.

## Mount a FastAPI or ASGI app inside `st.App`

Mounting also works in the reverse direction. When Streamlit owns the root URL (`/`) and you want to serve a FastAPI service (complete with Pydantic validation and OpenAPI docs) or any other ASGI app alongside it, pass Starlette's `Mount` in `st.App(..., routes=[...])`:

```python
# asgi_app.py
from pathlib import Path

from fastapi import FastAPI
from starlette.routing import Mount
import streamlit as st

from services import get_summary

api = FastAPI(title="Analytics API")


@api.get("/summary")
async def summary():
    return get_summary()


app = st.App(
    Path(__file__).with_name("streamlit_app.py"),
    routes=[Mount("/api", app=api)],
)
```

Launch with `streamlit run asgi_app.py` (or `uvicorn asgi_app:app --host 0.0.0.0 --port 8501`). Streamlit is served at `http://localhost:8501/`, your FastAPI endpoint at `http://localhost:8501/api/summary`, and interactive OpenAPI docs at `http://localhost:8501/api/docs`.

<Note>

Starlette's `Mount` does not automatically run a mounted sub-app's `lifespan`. If your mounted FastAPI app defines its own `lifespan` hook (for example, to open and close a database pool), enter it inside `st.App`'s `lifespan` with `async with api.router.lifespan_context(api): yield`.

</Note>

## Add REST, webhook, and health routes directly to `st.App`

If Streamlit owns the root URL and you only need a handful of HTTP endpoints, attach Starlette `Route` or `Mount` objects directly to `st.App`:

```python
# asgi_app.py
import streamlit as st
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.routing import Route

from services import get_summary


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        return response


async def summary_endpoint(request):
    return JSONResponse(get_summary())


async def webhook_endpoint(request):
    payload = await request.json()
    return JSONResponse({"received": True, "event": payload.get("event")})


app = st.App(
    "streamlit_app.py",
    routes=[
        Route("/api/v1/summary", summary_endpoint, methods=["GET"]),
        Route("/webhooks/events", webhook_endpoint, methods=["POST"]),
    ],
    middleware=[Middleware(SecurityHeadersMiddleware)],
)
```

User middleware runs before Streamlit's internal middleware (which already handles selective gzip compression, so avoid adding Starlette's stock `GZipMiddleware`). For an end-to-end WebSocket mounting example with `python-socketio`, see [Stream real-time logs with Socket.IO](/develop/tutorials/execution-flow/stream-logs-with-socketio).

## Configure error monitoring and programmatic secrets

`st.App` also lets you centralize production hooks outside your page scripts:

- **Error monitoring (`on_script_error`):** Capture uncaught exceptions from script runs and widget callbacks in tools like Sentry or Datadog. Returning `True` suppresses Streamlit's default exception display, so render any custom fallback UI (such as `st.error(...)`) inside the callback before returning `True`:

  ```python
  import sentry_sdk
  import streamlit as st

  sentry_sdk.init(dsn="...")


  def log_to_sentry(exc: Exception) -> None:
      sentry_sdk.capture_exception(exc)
      return None  # Keep Streamlit's default exception display


  app = st.App("streamlit_app.py", on_script_error=log_to_sentry)
  ```

- **Programmatic secrets (`secrets`):** Pass secrets fetched from a vault or environment variables into `st.secrets` without writing a `secrets.toml` file to disk:

  ```python
  import os
  import streamlit as st

  app = st.App(
      "streamlit_app.py",
      secrets={
          "database": {
              "host": os.environ["DB_HOST"],
              "password": os.environ["DB_PASSWORD"],
          }
      },
  )
  ```

## Ways to run an `st.App` launcher

You can launch an `st.App` module in three ways:

1. **With `streamlit run`** (recommended during local development for file watching and Streamlit CLI flags):

   ```bash
   streamlit run asgi_app.py
   ```

2. **With Uvicorn** (common in containers or when mounted inside FastAPI):

   ```bash
   uvicorn asgi_app:app --host 0.0.0.0 --port 8501
   ```

3. **Directly with `python` or `uv run`** using `app.run()` for self-contained launchers:

   ```python
   # asgi_app.py
   import streamlit as st

   app = st.App("streamlit_app.py")

   if __name__ == "__main__":
       app.run(config={"server.port": 8501})
   ```

## Constraints and production notes

Keep these constraints in mind when deploying `st.App`:

- **Avoid reserved Streamlit route prefixes:** Do not register custom routes under `/_stcore/`, `/media/`, `/component/`, or `/static/`. `st.App` raises a `ValueError` if a route conflicts with a reserved path.
- **One `st.App` instance per process:** Hosting multiple `st.App` instances with different `script_path` values in the same Python process is not supported because script-level configuration is pinned process-wide. Run separate containers or processes for separate apps.
- **Do not use multi-worker Uvicorn/Gunicorn on one port:** Streamlit stores user sessions, uploaded files, and media in the memory of the process handling the WebSocket connection. Running `uvicorn --workers 4` routes follow-up HTTP requests to random workers and breaks sessions. Instead, run one Uvicorn worker per replica and scale horizontally behind a load balancer with sticky sessions. For details, see [Scaling and production deployment](/deploy/concepts/production-scaling) and [Does Streamlit support the WSGI protocol?](/knowledge-base/deploy/does-streamlit-support-wsgi-protocol).
- **Relative `script_path` resolution:** When started via `uvicorn`, relative paths passed to `st.App(...)` resolve against the current working directory. Use `Path(__file__).with_name("streamlit_app.py")` for paths that work regardless of working directory.
