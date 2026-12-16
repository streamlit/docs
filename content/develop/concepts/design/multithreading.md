---
title: Threading in Streamlit
slug: /develop/concepts/design/multithreading
description: Learn about multithreading in Streamlit applications, including limitations, best practices, and techniques for implementing concurrent processes safely.
keywords: multithreading, threading, concurrency, streamlit threading, concurrent processes, thread safety, async programming, background tasks, parallel processing
---

# Multithreading in Streamlit

Multithreading is a type of concurrency, which improves the efficiency of computer programs. It's a way for processors to multitask. Streamlit uses threads within its architecture, which can make it difficult for app developers to include their own multithreaded processes. Streamlit does not officially support multithreading in app code, but this guide provides information on how it can be accomplished.

## Prerequisites

- You should have a basic understanding of Streamlit's [architecture](/develop/concepts/architecture/architecture).

## When to use multithreading

Multithreading is just one type of concurrency. Multiprocessing and coroutines are other forms of concurrency. You need to understand how your code is bottlenecked to choose the correct kind of concurrency.

- **Multithreading** runs multiple _threads_ within the current process.
- **Multiprocessing** runs multiple _processes_ and is inherently parallel, meaning that resources are split and multiple tasks are performed simultaneously. Therefore, multiprocessing is most helpful with compute-bound operations that would otherwise be bottlenecked by Python's [GIL](https://en.wikipedia.org/wiki/Global_interpreter_lock).
- **AsyncIO** runs _coroutines_ concurrently on a single thread.

Because multithreading and coroutines share a single process, they are not inherently parallel for CPU-bound Python code and instead allow resource switching. This makes them good choices when your code is stuck _waiting_ for something, like an IO operation. AsyncIO uses coroutines and may be preferable with many or very slow IO operations. Threading may be preferable with faster or synchronous IO operations.

Don't forget that Streamlit has [fragments](/develop/concepts/architecture/fragments) and [caching](/develop/concepts/architecture/caching), too! Use caching (including [caching async functions](/develop/concepts/architecture/caching#caching-async-functions) and `refresh_mode="background"`) to avoid unnecessarily repeating computations or IO operations. Use fragments to isolate a bit of code you want to update separately from the rest of the app, set `run_every` to stream periodic updates, or set `parallel=True` to [run independent fragments concurrently](/develop/concepts/architecture/fragments#run-fragments-in-parallel) during full-app reruns.

## Long-running and background tasks

Avoid running multi-minute blocking loops directly inside a script run — a blocking script keeps the user's session busy and, for CPU-heavy work, can slow down other users on the same server. Instead, offload the job and let a fragment poll its state so the UI stays interactive and the job survives reruns:

1. **For I/O-bound concurrent calls** (such as calling several APIs at once), prefer `async def` with `asyncio.gather` inside a cached function, or [`@st.fragment(parallel=True)`](/develop/concepts/architecture/fragments#run-fragments-in-parallel).
2. **For jobs that must survive reruns** (such as report exports, batch pipelines, or model runs), submit the work to a process-wide `ThreadPoolExecutor` cached with `@st.cache_resource` — or to an external worker queue such as Celery, RQ, Dramatiq, or an asynchronous warehouse query — store the job handle or ID in `st.session_state`, and poll progress inside [`@st.fragment(run_every="1s")`](/develop/api-reference/execution-flow/st.fragment):

```python
from concurrent.futures import ThreadPoolExecutor
import threading
import time
import streamlit as st


@st.cache_resource
def get_executor() -> ThreadPoolExecutor:
    return ThreadPoolExecutor(max_workers=4)


def run_long_job(steps: int, progress: dict[str, int], lock: threading.Lock) -> str:
    for i in range(steps):
        time.sleep(0.5)
        with lock:
            progress["done"] = i + 1
    return f"Completed {steps} steps"


if st.button("Start background job", type="primary"):
    lock = threading.Lock()
    progress = {"done": 0, "total": 10}
    st.session_state.job_lock = lock
    st.session_state.job_progress = progress
    st.session_state.job_result = None
    st.session_state.job_future = get_executor().submit(
        run_long_job, 10, progress, lock
    )

future = st.session_state.get("job_future")
is_running = future is not None and not future.done()


@st.fragment(run_every="1s" if is_running else None)
def job_status() -> None:
    current_future = st.session_state.get("job_future")
    if current_future is None:
        return
    if current_future.done():
        st.session_state.job_future = None
        st.session_state.job_result = current_future.result()
        st.rerun()  # Stop polling and display the final result
    with st.session_state.job_lock:
        done = st.session_state.job_progress["done"]
        total = st.session_state.job_progress["total"]
    st.progress(done / total, text=f"Running step {done}/{total}...")


job_status()

if result := st.session_state.get("job_result"):
    st.success(result)
```

For multi-replica deployments or jobs that must survive container restarts, submit work to an external worker queue (such as Celery, RQ, Dramatiq, or an asynchronous warehouse query) instead of using an in-process `ThreadPoolExecutor`. While the external job itself survives restarts, any job ID stored only in `st.session_state` does not — persist job IDs (and user ownership) in a database, Redis, or URL query parameters if users need to reconnect to running jobs after a restart or page reload. For real-time event streaming from external workers without polling, see [Stream real-time logs with Socket.IO](/develop/tutorials/execution-flow/stream-logs-with-socketio).

## Threads created by Streamlit

Streamlit creates the following types of threads in Python:

- The **server thread** runs the Starlette web (HTTP + WebSocket) server on Uvicorn.
- **Script threads** run page code for user sessions. A script thread may execute multiple reruns for its session, and Streamlit may start a new script thread if the current one stops.
- **Parallel fragment worker threads** run [fragments](/develop/concepts/architecture/fragments#run-fragments-in-parallel) that use `parallel=True` during full-app reruns. Each script run uses its own thread pool, which you can size with the `runner.parallelMaxWorkers` [config option](/develop/api-reference/configuration/config.toml#runner). Streamlit attaches the session's `ScriptRunContext` to these workers, but some commands are restricted while fragments run in parallel.
- **Cache refresh threads** recompute expired values for functions decorated with [`st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data) or [`st.cache_resource`](/develop/api-reference/caching-and-state/st.cache_resource) that use `refresh_mode="background"`. All sessions share these threads, and they run without a `ScriptRunContext`. Therefore, functions that refresh in the background can't use session-specific features like `st.session_state` and shouldn't display elements.

Streamlit also uses other worker threads internally. For example, a worker thread runs the callable you pass to the `data` parameter of [`st.download_button`](/develop/api-reference/widgets/st.download_button). Like cache refresh threads, these threads don't have a `ScriptRunContext`.

When a user connects to your app, this creates a new session and runs the page code in a script thread to initialize the app for that user. As the page code runs, it renders elements in the user's browser tab and reports state back to the server. When the user interacts with the app, Streamlit reruns the page code, re-rendering the elements in the browser tab and updating state on the server. A rerun may use the current script thread or a newly created one, so don't rely on thread identity across reruns.

This is a simplified illustration to show how Streamlit works:

![Each user session uses script threads to communicate between the user's front end and the Streamlit server.](/images/concepts/Streamlit-threading.svg)

## `streamlit.errors.NoSessionContext`

Many Streamlit commands, including `st.session_state`, expect to be called from a script thread. When Streamlit is running as expected, such commands use the `ScriptRunContext` attached to the script thread to ensure they work within the intended session and update the correct user's view. When those Streamlit commands can't find any `ScriptRunContext`, they either raise a `streamlit.errors.NoSessionContext` exception or have no effect on the user's session. For example, writing to a container from a custom thread raises `NoSessionContext`, but `st.write` doesn't display anything and `st.session_state` doesn't access the user's Session State. Depending on your logger settings, you may also see a console message identifying a thread by name and warning, "missing ScriptRunContext!"

## Creating custom threads

When you work with IO-heavy operations like remote query or data loading, you may need to mitigate delays. A general programming strategy is to create threads and let them work concurrently. However, if you do this in a Streamlit app, these custom threads may have difficulty interacting with your Streamlit server.

This section introduces two patterns to let you create custom threads in your Streamlit app. These are only patterns to provide a starting point rather than complete solutions.

### Option 1: Do not use Streamlit commands within a custom thread

If you don't call Streamlit commands from a custom thread, you can avoid the problem entirely. Luckily Python threading provides ways to start a thread and collect its result from another thread.

In the following example, five custom threads are created from the script thread. After the threads are finished running, their results are displayed in the app.

```python
import streamlit as st
import time
from threading import Thread


class WorkerThread(Thread):
    def __init__(self, delay):
        super().__init__()
        self.delay = delay
        self.return_value = None

    def run(self):
        start_time = time.time()
        time.sleep(self.delay)
        end_time = time.time()
        self.return_value = f"start: {start_time}, end: {end_time}"


delays = [5, 4, 3, 2, 1]
threads = [WorkerThread(delay) for delay in delays]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
for i, thread in enumerate(threads):
    st.header(f"Thread {i}")
    st.write(thread.return_value)

st.button("Rerun")
```

<Cloud name="doc-multithreading-no-st-commands-batched" height="700px" />

If you want to display results in your app as various custom threads finish running, use containers. In the following example, five custom threads are created similarly to the previous example. However, five containers are initialized before running the custom threads and a `while` loop is used to display results as they become available. Since the Streamlit `write` command is called outside of the custom threads, this does not raise an exception.

```python
import streamlit as st
import time
from threading import Thread


class WorkerThread(Thread):
    def __init__(self, delay):
        super().__init__()
        self.delay = delay
        self.return_value = None

    def run(self):
        start_time = time.time()
        time.sleep(self.delay)
        end_time = time.time()
        self.return_value = f"start: {start_time}, end: {end_time}"


delays = [5, 4, 3, 2, 1]
result_containers = []
for i, delay in enumerate(delays):
    st.header(f"Thread {i}")
    result_containers.append(st.container())

threads = [WorkerThread(delay) for delay in delays]
for thread in threads:
    thread.start()
thread_lives = [True] * len(threads)

while any(thread_lives):
    for i, thread in enumerate(threads):
        if thread_lives[i] and not thread.is_alive():
            result_containers[i].write(thread.return_value)
            thread_lives[i] = False
    time.sleep(0.5)

for thread in threads:
    thread.join()

st.button("Rerun")
```

<Cloud name="doc-multithreading-no-st-commands-iterative" height="700px" />

### Option 2: Expose `ScriptRunContext` to the thread

If you want to call Streamlit commands from within your custom threads, you must attach the correct `ScriptRunContext` to the thread.

<Warning>

- This is not officially supported and may change in a future version of Streamlit.
- This may not work with all Streamlit commands.
- Ensure custom threads do not outlive the script run during which the `ScriptRunContext` was attached. Leaking of `ScriptRunContext` may cause security vulnerabilities, fatal errors, or unexpected behavior.

</Warning>

In the following example, a custom thread with `ScriptRunContext` attached can call `st.write` without a warning.

```python
import streamlit as st
from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
import time
from threading import Thread


class WorkerThread(Thread):
    def __init__(self, delay, target):
        super().__init__()
        self.delay = delay
        self.target = target

    def run(self):
        # runs in custom thread, but can call Streamlit APIs
        start_time = time.time()
        time.sleep(self.delay)
        end_time = time.time()
        self.target.write(f"start: {start_time}, end: {end_time}")


delays = [5, 4, 3, 2, 1]
result_containers = []
for i, delay in enumerate(delays):
    st.header(f"Thread {i}")
    result_containers.append(st.container())

threads = [
    WorkerThread(delay, container)
    for delay, container in zip(delays, result_containers)
]
for thread in threads:
    add_script_run_ctx(thread, get_script_run_ctx())
    thread.start()

for thread in threads:
    thread.join()

st.button("Rerun")
```

<Cloud name="doc-multithreading-expose-context" height="700px" />
