---
title: Does Streamlit always rerun the entire script from top to bottom?
slug: /knowledge-base/using-streamlit/avoid-full-script-reruns
description: Learn why production Streamlit apps do not recompute or reload the whole page on every interaction, thanks to automatic frontend message caching, client-side interactions, caching, fragments, callbacks with keyed fragment reruns, on_change="ignore", and forms.
keywords: rerun, full script rerun, top to bottom, always rerun, frontend message cache, slider rerun, on_change ignore, st.form, st.fragment, targeted rerun, st.rerun, caching, performance, partial rerun
---

# Does Streamlit always rerun the entire script from top to bottom?

**No — that's only the default.** Top-to-bottom execution keeps simple apps genuinely simple: you write readable Python with no callback graphs to wire up and no stale UI state to debug. When an app grows into a complex, high-traffic dashboard or workflow tool, you don't need to rewrite it — Streamlit's automatic optimizations plus a few straightforward patterns keep interactions fast while preserving the same clean programming model.

## What Streamlit optimizes automatically

Even without adding any decorators or callbacks, an interaction does **not** reload the browser page or re-send every large payload:

- **In-place UI updates:** Streamlit sends delta messages over WebSocket and updates the existing page in place without reloading the browser. Elements whose identity stays the same (such as widgets and elements with a stable `key`) preserve their state.
- **Frontend message cache:** While small unchanged messages are re-sent, eligible large elements (such as large dataframes and charts) are hashed and cached in the browser. When a rerun emits the same cached element, Streamlit sends a small hash reference instead of re-transmitting the payload over the WebSocket.
- **Fast reruns (`runner.fastReruns`):** Enabled by default, [`runner.fastReruns`](/develop/api-reference/configuration/config.toml#runner) starts a new full-script run immediately when a new interaction arrives and requests cooperative cancellation of the previous runner (blocking external calls like database queries may still finish in the background).
- **Interactions that avoid rerunning your script:** In-browser `st.dataframe` sorting, scrolling, search, column resizing/pinning, and CSV download (and lazy-mode scrolling/sorting, which makes lightweight server requests without rerunning your script); chart tooltips, legend toggles, ECharts `dataZoom`, and Altair linked brushing (with default `on_select="ignore"`); switching `st.tabs` or toggling `st.expander`/`st.popover` (default `on_change="ignore"`); and browser-side input validation (`required`, `min_value`, `validate`) all avoid full app script reruns.

## Built-in controls used in production apps

Most production Streamlit apps combine a handful of built-in features so only the code that needs to run actually runs:

1. **Caching (`@st.cache_data` and `@st.cache_resource`):** Skip expensive queries, transforms, and model loads across reruns and users. Pair `ttl` with `refresh_mode="background"` so expired entries refresh asynchronously without making users wait.
2. **`on_change="ignore"` (browser-buffered widgets):** Available on stateful input widgets such as `st.slider`, `st.selectbox`, `st.text_input`, and `st.number_input`. Users can adjust multiple filters or sliders in the browser with **zero Python reruns**; your script receives all buffered values on the next rerun (for example, when clicking **Apply**).
3. **[`st.form`](/develop/api-reference/execution-flow/st.form):** Groups related inputs together and triggers one rerun only when the user clicks `st.form_submit_button`.
4. **[`@st.fragment`](/develop/api-reference/execution-flow/st.fragment):** Isolates an independent section of your page. Interacting with widgets inside the fragment reruns only that function, leaving the rest of the script untouched. Add `parallel=True` to run independent fragments concurrently during full reruns.
5. **Callbacks with targeted fragment reruns (`st.rerun("key")`):** Give a fragment a stable name with `@st.fragment(key="results")` and call `st.rerun("results")` (or `st.rerun(["charts", "table"])`) inside an outside widget's `on_click` or `on_change` callback to rerun only those named fragments.
6. **Lazy hidden containers (`on_change="rerun"` + `.open`):** Skip expensive work inside unselected tabs, collapsed expanders, or closed popovers until a user actually opens them.

```python
import streamlit as st

# 1. Buffer slider edits in the browser (zero reruns while dragging)
st.slider("Budget ($)", 10_000, 100_000, 50_000, step=5_000, key="budget", on_change="ignore")
st.slider("Target ROAS", 1.0, 5.0, 2.5, step=0.1, key="target_roas", on_change="ignore")


# 2. Isolate results in a keyed fragment and read the latest values from Session State
@st.fragment(key="results")
def results_panel() -> None:
    projected = st.session_state.budget * st.session_state.target_roas
    st.metric("Projected revenue", f"${projected:,.0f}", border=True)


# 3. Trigger only the "results" fragment from a button callback
st.button("Calculate", type="primary", on_click=lambda: st.rerun("results"))
results_panel()
```

For a complete decision guide comparing all rerun controls, see [Controlling reruns](/develop/concepts/architecture/controlling-reruns), [Handle slow calculations in interactive apps](/develop/tutorials/execution-flow/slow-calculations-and-buffered-inputs), and [Optimizing app performance](/develop/concepts/design/performance).
