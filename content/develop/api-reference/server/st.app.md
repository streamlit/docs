---
title: st.App
slug: /develop/api-reference/server/st.app
description: st.App lets you configure the underlying Starlette server for your Streamlit app, enabling custom HTTP routes, middleware, lifecycle hooks, and ASGI integration.
keywords: st.App, ASGI, Starlette, server, middleware, routes, lifecycle, configuration
---

<Autofunction function="streamlit.App" />

## Share a Python service layer with REST and webhook routes

Keep shared business logic in its own Python module so both `streamlit_app.py` and your custom Starlette routes can import it without importing the ASGI wrapper back into the Streamlit script. Launch the wrapper with `streamlit run asgi_app.py` (or `uvicorn asgi_app:app --port 8501`):

```python
# services.py
def get_summary() -> dict[str, object]:
    """Shared business logic imported by both streamlit_app.py and custom routes."""
    return {"active_accounts": 128, "open_alerts": 3}
```

```python
# asgi_app.py
import streamlit as st
from starlette.responses import JSONResponse
from starlette.routing import Route

from services import get_summary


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
)
```

Avoid reserved Streamlit route prefixes (`/_stcore/`, `/media/`, `/component/`, `/static/`).

## Mount Streamlit inside an existing FastAPI app

If an existing FastAPI or Starlette service owns the root URL, mount your `st.App` at a subpath and pass `streamlit_app.lifespan()` to FastAPI so Streamlit's runtime starts and shuts down cleanly:

```python
# main.py
from fastapi import FastAPI
import streamlit as st

streamlit_app = st.App("streamlit_app.py")
fastapi_app = FastAPI(lifespan=streamlit_app.lifespan())


@fastapi_app.get("/api/health")
async def health():
    return {"status": "ok"}


fastapi_app.mount("/dashboard", streamlit_app)
```

Launch with `uvicorn main:fastapi_app --host 0.0.0.0 --port 8000`. Mounting also works in reverse — pass `routes=[Mount("/api", app=fastapi_app)]` to `st.App` when Streamlit owns `/` and FastAPI (or another ASGI app) lives at a subpath. For a complete walkthrough covering both directions, combined lifespans, middleware, `on_script_error`, programmatic secrets, and production deployment caveats, see [ASGI and FastAPI integration](/develop/concepts/architecture/asgi-and-fastapi).

For an end-to-end WebSocket mounting example, see [Stream real-time logs with Socket.IO](/develop/tutorials/execution-flow/stream-logs-with-socketio).

<GitHubIssuesHint label="feature:st.App" name="st.App" />
