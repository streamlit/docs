---
title: Run your Streamlit app
slug: /develop/concepts/architecture/run-your-app
description: Learn how to run Streamlit apps locally, set parameters, configure environment variables, and understand the execution model for development and production.
keywords: streamlit run, app execution, local development, environment variables, command line parameters, app startup, development server, production deployment
---

# Run your Streamlit app

Working with Streamlit is simple. First you sprinkle a few Streamlit commands into a normal Python script, and then you run it. We list few ways to run your script, depending on your use case.

## Use streamlit run

Once you've created your script, say `your_script.py`, the easiest way to run it is with `streamlit run`:

```bash
streamlit run your_script.py
```

As soon as you run the script as shown above, a local Streamlit server will spin up and your app will open in a new tab in your default web browser.

### Pass arguments to your script

When passing your script some custom arguments, they must be passed after two dashes. Otherwise the arguments get interpreted as arguments to Streamlit itself:

```bash
streamlit run your_script.py [-- script args]
```

### Pass a URL to streamlit run

You can also pass a URL to `streamlit run`! This is great when your script is hosted remotely, such as a GitHub Gist. For example:

```bash
streamlit run https://raw.githubusercontent.com/streamlit/demo-uber-nyc-pickups/master/streamlit_app.py
```

## Run Streamlit as a Python module

Another way of running Streamlit is to run it as a Python module. This is useful when configuring an IDE like PyCharm to work with Streamlit:

```bash
# Running
python -m streamlit run your_script.py
```

```bash
# is equivalent to:
streamlit run your_script.py
```

## Run with `st.App` or an ASGI server

Because Streamlit runs on Starlette and Uvicorn, you can wrap your script with [`st.App`](/develop/api-reference/server/st.app) to add custom HTTP routes, middleware, or lifespan hooks, mount Streamlit inside an existing FastAPI or Starlette application, or serve it directly with Uvicorn:

```python
# asgi_app.py
import streamlit as st

app = st.App("your_script.py")
```

```bash
uvicorn asgi_app:app --host 0.0.0.0 --port 8501
```

For FastAPI mounting examples, custom routes, error monitoring (`on_script_error`), and production caveats, see [ASGI and FastAPI integration](/develop/concepts/architecture/asgi-and-fastapi).

## Run your app for AI agents

AI agents can use a running app without a browser through the experimental agent API. This lets a coding agent check its own changes, and lets assistants like Claude and ChatGPT use your app as a tool over MCP. To turn it on for one run, pass the configuration option on the command line:

```bash
streamlit run your_script.py --server.enableAgentApi=true
```

For details, see [Agent-accessible apps](/develop/concepts/ai-agents/agent-access).
