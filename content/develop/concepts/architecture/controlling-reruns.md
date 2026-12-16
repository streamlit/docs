---
title: Controlling reruns
slug: /develop/concepts/architecture/controlling-reruns
description: Learn why Streamlit's top-to-bottom execution keeps simple apps simple, what Streamlit optimizes automatically (in-place UI updates, frontend message caching, client-side interactions), and how to scale advanced apps with caching, fragments, callbacks, on_change="ignore", and forms.
keywords: controlling reruns, avoid full script reruns, rerun model, top to bottom, frontend message cache, forward message cache, incremental updates, st.fragment, keyed fragment, st.rerun, on_change ignore, st.form, st.cache_data, partial reruns, targeted reruns
---

# Controlling reruns

Streamlit's execution model is designed around a simple idea: **keep simple apps simple, and let you add targeted performance controls only where your app actually needs them.**

By default, Streamlit runs your Python script from top to bottom whenever a user interacts with a widget. That model is a deliberate strength:

- **No callback boilerplate:** Your UI is a plain, linear Python description of the current state — no manual event wiring or callback dependency graphs to maintain.
- **No out-of-sync UI bugs:** Because the rendered view is derived directly from your script, you don't have to remember which charts or metrics depend on which filter.
- **Easy for people and coding agents to read and maintain:** The query, logic, and output sit side by side, so teams can review changes quickly and coding agents can build and update apps reliably.

As an app grows from a quick script into a multi-panel dashboard or workflow app, you never have to rewrite it or switch programming models. Most fast production apps follow a simple progression:

1. **Start with plain Python:** Streamlit's in-place WebSocket updates, frontend message cache, and built-in table/chart/container interactions keep everyday apps responsive automatically.
2. **Add caching for expensive work:** Decorate slow queries, data transforms, or model loads with [`@st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data) or [`@st.cache_resource`](/develop/api-reference/caching-and-state/st.cache_resource). Running Python takes milliseconds — caching removes the expensive work, and for many production apps it's all you need.
3. **Scope or batch updates where it matters:** Add [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) (including `parallel=True` or keyed `st.rerun("key")`), `on_change="ignore"`, or [`st.form`](/develop/api-reference/execution-flow/st.form) to isolate heavy sections while keeping the exact same readable Python inside each block.

## What Streamlit optimizes automatically

Even without adding any decorators or callbacks, a rerun does **not** reload the browser page or re-send every large payload from scratch:

- **In-place UI updates (no page reload):** Streamlit sends delta messages over a persistent WebSocket connection and updates the existing page in place. Elements whose identity stays the same across reruns (such as widgets and elements with a stable `key`) preserve their state instead of remounting.
- **Frontend message cache:** While small unchanged messages are still sent on a rerun, eligible large elements — such as large dataframes and charts — are hashed and cached in the browser. When a rerun emits the same cached element again, Streamlit sends a lightweight hash reference instead of re-transmitting the full payload over the WebSocket.
- **Fast reruns (`runner.fastReruns`):** Enabled by default, [`runner.fastReruns`](/develop/api-reference/configuration/config.toml#runner) starts a new full-script run immediately when a new interaction arrives and requests cooperative cancellation of the previous runner (note that blocking external calls like an in-flight database query may still finish before stopping; fragment reruns are handled separately).
- **Interactions that avoid rerunning your script:** Many everyday interactions happen without rerunning your Python app script:
  - **Tables (`st.dataframe`):** For in-browser tables, scrolling, sorting, column resizing, hiding, pinning, reordering, searching, copying cells, and CSV download run purely in the browser. In lazy mode (`lazy=True` or automatic for large compatible dataframes), scrolling and sorting make lightweight server requests without rerunning your app script (browser search and CSV download are unavailable in lazy mode).
  - **Charts:** Tooltips, legend toggles, ECharts `dataZoom` sliders and `visualMap` filters, and Altair/Vega-Lite linked brushing (with the default `on_select="ignore"`).
  - **Containers:** Switching `st.tabs`, toggling `st.expander`, and opening `st.popover` (all default to `on_change="ignore"`).
  - **Input validation:** Opt-in parameters like `required`, `min_value`, `max_value`, `max_chars`, `validate`, and `type="email"`/`"url"` reject invalid values in the browser before triggering a rerun (see [Validate input in the browser](/develop/concepts/design/performance#validate-input-in-the-browser)).

### What actually happens on an interaction

1. **Callback (optional):** If the widget has an `on_change` or `on_click` callback, it runs first.
2. **Scoped Python execution:** Only the target scope runs — a single `@st.fragment`, one or more keyed fragments (`st.rerun("key")`), or the script with `@st.cache_data` / `@st.cache_resource` skipping cached work.
3. **WebSocket deltas and message caching:** Streamlit sends delta messages over WebSocket, replacing eligible large unchanged messages with hash references from the frontend message cache.
4. **In-place frontend update:** The frontend reconciles the updated delta tree in place without reloading the browser page.

## Scale from simple scripts to fast, complex apps

When an app grows beyond a simple script, combine a few built-in patterns to cache data, isolate heavy panels, or batch inputs — without leaving plain Python:

| Goal | Tool | What runs on interaction |
| --- | --- | --- |
| Skip expensive queries, transforms, or model loads | [`@st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data), [`@st.cache_resource`](/develop/api-reference/caching-and-state/st.cache_resource) | Fast cache hit (`refresh_mode="background"` serves stale values for one extra `ttl` by default while refreshing; callers wait after hard expiry) |
| Let users edit sliders or text inputs with **zero** reruns until they click a button | `on_change="ignore"` | Nothing until the next rerun (for example, an **Apply** button) |
| Batch a group of inputs into one submission | [`st.form`](/develop/api-reference/execution-flow/st.form) | Nothing until `st.form_submit_button` is clicked |
| Reject invalid input before it reaches Python | [Client-side validation](/develop/concepts/design/performance#validate-input-in-the-browser) (`required`, `min_value`/`max_value`, `validate`, `type="email"`/`"url"`) | Nothing when input is invalid (always validate sensitive inputs in Python too) |
| Keep an interactive chart, table, or control panel self-contained | [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) | Only the fragment function |
| Update one or more specific sections from an **outside** widget or button | `@st.fragment(key="...")` + `on_change=lambda: st.rerun("...")` | Only the callback and the named fragment(s) |
| Skip work inside hidden tabs, expanders, or popovers | `on_change="rerun"` + `.open` | The surrounding script still runs, while expensive code guarded by `if container.open:` is skipped when closed |
| Overlap multiple slow, independent sections on full reruns | `@st.fragment(parallel=True)` | Independent fragments run concurrently in threads |

## Common patterns

### 1. Cache expensive queries, computations, and models

Wrap slow data loads and expensive computations in `@st.cache_data`, and shared objects like database clients or ML models in `@st.cache_resource`, so reruns hit the cache in milliseconds instead of recomputing. Apply fast interactive filters outside the cached function, and add `refresh_mode="background"` so expired entries serve the cached value immediately for up to one additional `ttl` by default while refreshing in the background (callers wait for recomputation only after hard expiry):

```python
import streamlit as st


@st.cache_data(ttl="15m", refresh_mode="background")
def load_orders():
    return fetch_orders_from_warehouse()


region = st.selectbox("Region", ["All", "Americas", "EMEA", "APAC"])
orders = load_orders()
filtered = orders if region == "All" else orders[orders["region"] == region]
st.dataframe(filtered)
```

For cache sizing and invalidation strategies, see [Caching overview](/develop/concepts/architecture/caching).

### 2. Buffer inputs in the browser (`on_change="ignore"` and `st.form`)

When users adjust multiple controls before running an expensive calculation, prevent intermediate reruns:

- Use **`st.form`** when every input in the group is submitted together and no input needs to dynamically update another input's options.
- Use **`on_change="ignore"`** when you want zero reruns on specific widgets while other widgets on the same page remain immediately reactive:

```python
import streamlit as st

st.slider("Budget ($)", 10_000, 100_000, 50_000, step=5_000, key="budget", on_change="ignore")
st.slider("Target ROAS", 1.0, 5.0, 2.5, step=0.1, key="roas", on_change="ignore")

if st.button("Run forecast", type="primary"):
    result = run_forecast(st.session_state.budget, st.session_state.roas)
    st.metric("Projected revenue", f"${result:,.0f}")
```

### 3. Scope reruns to a section with `@st.fragment`

Wrap an independent section — such as a chart with its own controls, a live search box, or a live-polling KPI card (`run_every="30s"`) — in `@st.fragment`. Interactions with widgets inside the fragment rerun only that function:

```python
import streamlit as st


@st.fragment
def search_panel():
    query = st.text_input("Search accounts", type="search", live=True)
    st.dataframe(search_accounts(query), hide_index=True)


search_panel()
```

### 4. Trigger targeted updates from outside controls with keyed fragments

When a control *outside* a section (such as a top filter bar or sidebar button) should update only one or two panels instead of the entire page, name each fragment with `key=` and call [`st.rerun`](/develop/api-reference/execution-flow/st.rerun) from the widget's `on_change` or `on_click` callback:

```python
import streamlit as st


@st.fragment(key="summary_kpis")
def summary_kpis():
    region = st.session_state.get("region", "Americas")
    st.metric(f"{region} revenue", format_revenue(region), border=True)


@st.fragment(key="regional_chart")
def regional_chart():
    region = st.session_state.get("region", "Americas")
    st.bar_chart(load_regional_series(region))


st.selectbox(
    "Region",
    ["Americas", "EMEA", "APAC"],
    key="region",
    on_change=lambda: st.rerun(["summary_kpis", "regional_chart"]),
)

summary_kpis()
regional_chart()
```

Only the callback and the two targeted fragments execute. Every other element on the page stays untouched — giving you targeted updates without building or maintaining a separate callback graph. Note that keyed `st.rerun("<key>")` is only valid inside a widget callback (`on_change` or `on_click`); calling it directly in the main script or a fragment body raises an error. If another callback in the same interaction returns normally or calls `st.rerun()`, the interaction escalates to a full-app rerun.

### 5. Skip hidden content and run independent sections in parallel

By default, Streamlit executes code inside every tab, expander, and popover on full reruns even when collapsed. Set `on_change="rerun"` on the container and guard expensive code with `.open`:

```python
overview, diagnostics = st.tabs(["Overview", "Diagnostics"], on_change="rerun")

if overview.open:
    with overview:
        render_overview()

if diagnostics.open:
    with diagnostics:
        render_expensive_diagnostics()  # Only runs when this tab is active
```

When a full rerun *does* need to load several slow, independent panels (such as separate database queries), decorate each with `@st.fragment(parallel=True)` and wrap the call in `st.skeleton` so they run concurrently instead of sequentially.

## Putting it together

Most production Streamlit apps combine these layers naturally:

1. **Cache** shared data loads with `@st.cache_data(ttl=..., refresh_mode="background")`.
2. **Isolate** interactive sections with `@st.fragment` (and `@st.fragment(parallel=True)` for concurrent initial loads).
3. **Target** updates from global controls with `on_change="ignore"` or keyed `st.rerun("...")` callbacks.
4. **Rely** on Streamlit's automatic delta diffing and frontend message cache for everything else.

For an end-to-end walkthrough combining buffered sliders, scenario fragments, targeted `st.rerun("key")`, `st.skeleton`, and `async`/`await`, see [Handle slow calculations in interactive apps](/develop/tutorials/execution-flow/slow-calculations-and-buffered-inputs) and [Optimizing app performance](/develop/concepts/design/performance).
