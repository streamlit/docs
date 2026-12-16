---
title: Speed up your app with parallel fragments
slug: /develop/tutorials/execution-flow/run-fragments-in-parallel
description: Learn how to run Streamlit fragments concurrently with parallel=True to load slow, independent operations like database queries and API calls at the same time.
keywords: parallel fragments, st.fragment, parallel, concurrency, threading, performance, slow queries, api calls, execution flow, app performance, st.skeleton, st.grid
---

# Speed up your app with parallel fragments

Streamlit lets you turn functions into [fragments](/develop/concepts/architecture/fragments), which can rerun independently from the full script. By default, fragments run one after another on the main thread. If your app has several slow operations, you can run them at the same time by setting `parallel=True` in the [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) decorator. During a full-app rerun, Streamlit dispatches each parallel fragment to a thread pool so they execute concurrently instead of blocking each other.

Not every slow operation is a good candidate for `parallel=True`. Before marking a fragment parallel, check whether it's truly independent of your app's other fragments. Independent operations don't need each other's output and don't mutate shared state. For example:

- Three API calls to unrelated services (such as a weather API, a currency-conversion API, and a news headlines API) where none of the responses feed into the others.
- Two database queries against unrelated tables, such as loading a product catalog and loading a list of open support tickets.
- Processing several independent items where each item runs on its own.

Avoid `parallel=True` for pure-Python CPU-bound work on standard (GIL) Python builds — threads share the GIL, so CPU-heavy Python code doesn't overlap and busy workers can delay the page's first paint. Also note that `parallel=True` applies to full-app reruns; `run_every` triggers fragment-scoped reruns, which execute sequentially.

## Applied concepts

- Use `@st.fragment(parallel=True)` to run slow, independent fragments concurrently during full-app reruns.
- Lay out equal-width bordered cards in a responsive [`st.grid`](/develop/api-reference/layout/st.grid) that reflows cleanly as available width changes.
- Paint the layout first with [`st.skeleton`](/develop/api-reference/status/st.skeleton) and [`st.spinner`](/develop/api-reference/status/st.spinner) so every card reserves its size on both initial load and fragment-only refreshes.
- Store each fragment's result under its own Session State key to avoid race conditions.

## Prerequisites

- This tutorial requires the following version of Streamlit:

  ```text
  streamlit>=1.68.0
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [fragments](/develop/concepts/architecture/fragments) and [Session State](/develop/concepts/architecture/session-state).

## Summary

In this example, you'll build a responsive card grid that loads data from three independent, slow sources. Without parallel fragments, the app waits for each source in turn, so the total load time is the sum of all three. By marking each source's fragment with `parallel=True`, the main script paints all three card frames and skeletons immediately, the three loads run concurrently during a full-app rerun, and the app finishes in about the time of the slowest single source.

You'll simulate slow work with `time.sleep`, but in a real app these fragments would run database queries, call external APIs, or perform other independent, time-consuming work.

Here's a look at what you'll build:

<Collapse title="Complete code" expanded={false}>

```python
import random
import time

import streamlit as st


def slow_load(source_name, seconds):
    start = time.perf_counter()
    # Dummy sleep to simulate a slow API or database call.
    time.sleep(seconds)
    elapsed = time.perf_counter() - start
    return {
        "source": source_name,
        "value": random.randint(0, 100),
        "elapsed": elapsed,
    }


st.title("Parallel data loading", anchor=False)


@st.fragment(parallel=True)
def load_sales():
    with st.skeleton():
        with st.spinner("Loading sales data..."):
            result = slow_load("Sales", 2.8)
        st.session_state["sales_result"] = result
        st.metric("Orders", result["value"])
        st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
        st.button(
            "Refresh",
            icon=":material/refresh:",
            type="tertiary",
            key="refresh_sales",
        )


@st.fragment(parallel=True)
def load_traffic():
    with st.skeleton():
        with st.spinner("Loading traffic data..."):
            result = slow_load("Traffic", 1.9)
        st.session_state["traffic_result"] = result
        st.metric("Visitors", result["value"])
        st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
        st.button(
            "Refresh",
            icon=":material/refresh:",
            type="tertiary",
            key="refresh_traffic",
        )


@st.fragment(parallel=True)
def load_inventory():
    with st.skeleton():
        with st.spinner("Loading inventory data..."):
            result = slow_load("Inventory", 1.2)
        st.session_state["inventory_result"] = result
        st.metric("In stock", result["value"])
        st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
        st.button(
            "Refresh",
            icon=":material/refresh:",
            type="tertiary",
            key="refresh_inventory",
        )


grid = st.grid(3, border=True)
with grid.cell():
    st.markdown("**Sales**")
    with st.skeleton(height=140):
        load_sales()
with grid.cell():
    st.markdown("**Traffic**")
    with st.skeleton(height=140):
        load_traffic()
with grid.cell():
    st.markdown("**Inventory**")
    with st.skeleton(height=140):
        load_inventory()
```

</Collapse>

## Build the app

### Initialize your app and a slow data source

1. In `your-repository`, create a file named `app.py`.

1. In a terminal, change directories to `your-repository`, and start your app.

   ```bash
   streamlit run app.py
   ```

   Your app will be blank because you still need to add code.

1. In `app.py`, write the following:

   ```python
   import random
   import time

   import streamlit as st
   ```

   You'll use `time` to simulate slow work and `random` to generate sample values.

1. Save your `app.py` file, and view your running app.

1. In your app, select "**Always rerun**", or press the "**A**" key.

   Your preview will be blank but will automatically update as you save changes to `app.py`.

1. Return to your code.

1. Define a helper function to simulate a slow, independent data source.

   ```python
   def slow_load(source_name, seconds):
       start = time.perf_counter()
       # Dummy sleep to simulate a slow API or database call.
       time.sleep(seconds)
       elapsed = time.perf_counter() - start
       return {
           "source": source_name,
           "value": random.randint(0, 100),
           "elapsed": elapsed,
       }
   ```

   In a real app, you'd replace the `time.sleep` call with a database query, an API call, or another time-consuming operation.

1. Add a title to your app.

   ```python
   st.title("Parallel data loading", anchor=False)
   ```

### Define parallel fragments for each data source

Each data source is independent, so each one is a good candidate for its own parallel fragment. Each fragment writes its result to its own Session State key, which keeps the fragments from interfering with each other when they run concurrently.

1. Define a fragment to load your first source.

   ```python
   @st.fragment(parallel=True)
   def load_sales():
       result = slow_load("Sales", 2.8)
       st.session_state["sales_result"] = result
       st.metric("Orders", result["value"])
       st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
   ```

   The `parallel=True` argument tells Streamlit to dispatch this fragment to a thread pool during a full-app rerun so it can run at the same time as your other parallel fragments.

   Storing `result` in `st.session_state["sales_result"]` matters because `load_sales` runs concurrently with `load_traffic` and `load_inventory` in separate threads. Writing to a key that's unique to this fragment means no other fragment reads or writes it at the same time, so there is no race condition. If parallel fragments ever need to mutate a shared list or dictionary in Session State, guard each write with a `threading.Lock`.

1. Define fragments for your other sources in the same way, each writing to its own Session State key.

   ```python
   @st.fragment(parallel=True)
   def load_traffic():
       result = slow_load("Traffic", 1.9)
       st.session_state["traffic_result"] = result
       st.metric("Visitors", result["value"])
       st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")


   @st.fragment(parallel=True)
   def load_inventory():
       result = slow_load("Inventory", 1.2)
       st.session_state["inventory_result"] = result
       st.metric("In stock", result["value"])
       st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
   ```

### Call your fragments in a responsive grid

Use `st.grid(3, border=True)` to draw equal-width, bordered cards that automatically drop one column at a time on narrower screens. Drawing each card's border, title, and `st.skeleton(height=140)` in the main script paints the layout right away and holds each card at its final size while the fragments run concurrently.

1. Create a bordered three-column grid and call each fragment inside an `st.skeleton` block.

   ```python
   grid = st.grid(3, border=True)
   with grid.cell():
       st.markdown("**Sales**")
       with st.skeleton(height=140):
           load_sales()
   with grid.cell():
       st.markdown("**Traffic**")
       with st.skeleton(height=140):
           load_traffic()
   with grid.cell():
       st.markdown("**Inventory**")
       with st.skeleton(height=140):
           load_inventory()
   ```

   Each fragment renders inside its own grid cell (parallel fragments can't write to containers created outside their own body). Because `st.metric` is the first visible element each fragment writes, the outer skeleton holds the slot until `slow_load` returns and then swaps directly into the loaded metric.

1. Save your `app.py` file, and view your running app.

   All three bordered cards and their skeletons appear right away, then fill in card-by-card as each source finishes. Because the fragments run in parallel, your app finishes in about the time of the slowest source — around three seconds. Try changing `parallel=True` to `parallel=False` (or removing it) to see the difference: the app will take about six seconds because the fragments run one after another.

### Add per-card refresh buttons and inner skeletons

A fragment's own rerun (triggered by a button inside the fragment) only runs the fragment body — it does not re-enter the outer `with st.skeleton(height=140):` block in the main script. To show a labeled skeleton during fragment-only refreshes too, wrap each fragment's body in an inner `with st.skeleton():` and `with st.spinner(...)`.

1. Update `load_sales` to add an inner skeleton, spinner label, and refresh button.

   ```python
   @st.fragment(parallel=True)
   def load_sales():
       with st.skeleton():
           with st.spinner("Loading sales data..."):
               result = slow_load("Sales", 2.8)
           st.session_state["sales_result"] = result
           st.metric("Orders", result["value"])
           st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
           st.button(
               "Refresh",
               icon=":material/refresh:",
               type="tertiary",
               key="refresh_sales",
           )
   ```

   The inner `with st.skeleton():` needs no `height` parameter: on a full-app run the outer skeleton sizes the card, and on a fragment-only rerun the previous content holds its size under the inner skeleton. Placing `with st.spinner(...)` inside the skeleton labels the skeleton placeholder itself without adding a second spinner.

1. Update `load_traffic` and `load_inventory` the same way.

   ```python
   @st.fragment(parallel=True)
   def load_traffic():
       with st.skeleton():
           with st.spinner("Loading traffic data..."):
               result = slow_load("Traffic", 1.9)
           st.session_state["traffic_result"] = result
           st.metric("Visitors", result["value"])
           st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
           st.button(
               "Refresh",
               icon=":material/refresh:",
               type="tertiary",
               key="refresh_traffic",
           )


   @st.fragment(parallel=True)
   def load_inventory():
       with st.skeleton():
           with st.spinner("Loading inventory data..."):
               result = slow_load("Inventory", 1.2)
           st.session_state["inventory_result"] = result
           st.metric("In stock", result["value"])
           st.caption(f"Elapsed time: {result['elapsed']:.2f} seconds")
           st.button(
               "Refresh",
               icon=":material/refresh:",
               type="tertiary",
               key="refresh_inventory",
           )
   ```

1. Save your `app.py` file, and view your running app.

   On initial load, all three cards paint their borders, titles, and skeletons immediately (with each spinner label appearing shortly afterward), then fill in as their parallel fragments complete. Click any card's **Refresh** button to rerun just that fragment: its inner skeleton covers the card while it reloads in place without affecting the other two cards.

## Next steps

- Replace `slow_load` with your own slow operations, such as database queries or API calls, and wrap them with [`@st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data) (for example, `@st.cache_data(ttl="5m", show_spinner="Loading sales data...")`). Inside `st.skeleton`, cached hits update in place without flashing a skeleton, and custom `show_spinner` text automatically labels the skeleton on cache misses.
- If one card is much slower than the rest and you need controls (such as global filters) to stay responsive while it loads, place those controls in the main script rather than inside a fragment so they preempt the in-progress run.
- To learn more about parallel execution, including command restrictions and thread safety, see [Run fragments in parallel](/develop/concepts/architecture/fragments#run-fragments-in-parallel).
