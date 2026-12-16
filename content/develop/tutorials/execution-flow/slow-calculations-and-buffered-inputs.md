---
title: Handle slow calculations in interactive apps
slug: /develop/tutorials/execution-flow/slow-calculations-and-buffered-inputs
description: Keep interactive Streamlit apps responsive during slow optimizations and API calls using on_change="ignore", st.form, keyed @st.fragment reruns, @st.cache_data, st.skeleton, st.status, st.progress, and async/await.
keywords: slow calculations, on_change ignore, buffered widgets, st.form, st.fragment, targeted rerun, st.rerun, st.skeleton, st.status, st.progress, async, await, media mix modeling, scenario simulator
---

# Handle slow calculations in interactive apps

When an app runs a 15-second optimization, simulation, or external API workflow while users tweak half a dozen sliders, rerunning the entire script on every slider move makes the UI feel sluggish.

In this tutorial, you'll build a marketing media-mix budget allocator that combines browser-buffered inputs (`on_change="ignore"`), cached computations, independent side-by-side scenario fragments, layout-first skeletons (`st.skeleton`), step progress (`st.status` and `st.progress`), targeted fragment reruns (`st.rerun("key")`), and concurrent `async`/`await` I/O.

## Applied concepts

- Buffer multi-slider edits in the browser with zero reruns using `on_change="ignore"` (or [`st.form`](/develop/api-reference/execution-flow/st.form)).
- Compute only when the user clicks **Optimize budget**, and cache identical constraint sets with [`@st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data).
- Isolate Scenario A and Scenario B in independent [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) blocks so tweaking Scenario B never recomputes Scenario A.
- Trigger a single named fragment from an outside button callback with `@st.fragment(key="...")` and `st.rerun("...")`.
- Reserve chart space without layout shift using [`st.skeleton`](/develop/api-reference/status/st.skeleton), report multi-step progress with [`st.status`](/develop/api-reference/status/st.status) and [`st.progress`](/develop/api-reference/status/st.progress), and overlap concurrent network calls with `async def` and `asyncio.gather`.

## Prerequisites

- This tutorial requires the following Python libraries:

  ```text
  streamlit>=1.68.0
  pandas
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [Optimizing app performance](/develop/concepts/design/performance) and [Fragments](/develop/concepts/architecture/fragments).

## Summary

You'll build an interactive media-mix simulator where planners:

1. Drag six channel constraint sliders with **zero reruns** thanks to `on_change="ignore"`.
2. Click **Optimize budget** to run the cached solver while layout-first `st.skeleton` placeholders hold the metrics and chart slots and `st.status` + `st.progress` report progress.
3. Compare **Scenario A** and **Scenario B** side by side inside independent `@st.fragment` blocks so each scenario reruns on its own.
4. Refresh a named external benchmark fragment (`@st.fragment(key="benchmarks")`) using a targeted callback (`st.rerun("benchmarks")`) that fetches channel benchmarks concurrently with `async`/`await`.

<Collapse title="Complete code" expanded={false}>

`app.py`:

```python
import asyncio
import time
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Media-mix budget allocator", layout="wide")

CHANNELS = ["Search", "Paid social", "Display", "Video", "Events", "Partner"]
BASE_ROAS = {
    "Search": 3.4,
    "Paid social": 2.7,
    "Display": 1.8,
    "Video": 2.2,
    "Events": 2.5,
    "Partner": 3.1,
}


@st.cache_data(ttl="15m", show_spinner=False)
def optimize_budget(
    total_budget: int,
    caps: tuple[tuple[str, int], ...],
    _simulate_delay: bool = False,
) -> pd.DataFrame:
    """Allocate budget across channels subject to per-channel caps."""
    if _simulate_delay:
        time.sleep(1.5)

    cap_map = dict(caps)
    ranked = sorted(CHANNELS, key=lambda ch: BASE_ROAS[ch], reverse=True)
    remaining = total_budget
    allocations: list[dict[str, object]] = []

    for channel in ranked:
        spend = min(remaining, cap_map[channel])
        remaining -= spend
        expected_revenue = round(spend * BASE_ROAS[channel], 2)
        allocations.append(
            {
                "channel": channel,
                "spend": spend,
                "expected_revenue": expected_revenue,
                "roas": BASE_ROAS[channel],
            }
        )
    return pd.DataFrame(allocations)


async def fetch_channel_benchmark(channel: str) -> dict[str, object]:
    """Simulate a concurrent external API call for one channel."""
    await asyncio.sleep(0.05)
    return {
        "channel": channel,
        "industry_roas": round(BASE_ROAS[channel] * 0.9, 2),
    }


@st.cache_data(ttl="10m")
async def load_all_benchmarks() -> pd.DataFrame:
    rows = await asyncio.gather(*(fetch_channel_benchmark(ch) for ch in CHANNELS))
    return pd.DataFrame(rows)


def render_scenario(scenario_id: str, default_budget: int) -> None:
    st.subheader(f"Scenario {scenario_id}")
    state_key = f"committed_{scenario_id}"
    default_caps = tuple((ch, 40_000) for ch in CHANNELS)
    st.session_state.setdefault(
        state_key, {"budget": default_budget, "caps": default_caps}
    )

    budget = st.number_input(
        "Total quarterly budget ($)",
        min_value=50_000,
        max_value=300_000,
        value=default_budget,
        step=10_000,
        on_change="ignore",
        key=f"budget_{scenario_id}",
    )

    # All 6 sliders buffer in the browser with zero reruns
    caps: list[tuple[str, int]] = []
    cols = st.columns(2)
    for idx, channel in enumerate(CHANNELS):
        with cols[idx % 2]:
            cap = st.slider(
                f"{channel} max ($)",
                min_value=0,
                max_value=100_000,
                value=40_000,
                step=5_000,
                on_change="ignore",
                key=f"cap_{scenario_id}_{channel}",
            )
            caps.append((channel, int(cap)))

    run_clicked = st.button(
        f"Optimize Scenario {scenario_id}",
        type="primary",
        icon=":material/play_arrow:",
        key=f"run_{scenario_id}",
    )

    status_slot = st.container()
    # Reserve metric and chart slots before the slow solver runs so skeletons cover
    # them during uncached optimizations instead of leaving stale faded UI.
    metrics_slot = st.skeleton(height=90)
    chart_slot = st.skeleton(height=260)

    if run_clicked:
        st.session_state[state_key] = {"budget": int(budget), "caps": tuple(caps)}
        with status_slot:
            with st.status(f"Optimizing Scenario {scenario_id}", expanded=True) as status:
                progress = st.progress(0, text="Validating channel constraints...")
                progress.progress(45, text="Solving constrained allocation...")
                result = optimize_budget(int(budget), tuple(caps), _simulate_delay=True)
                progress.progress(100, text="Allocation complete.")
                status.update(label=f"Scenario {scenario_id} optimized", state="complete")
    else:
        committed = st.session_state[state_key]
        result = optimize_budget(committed["budget"], committed["caps"], _simulate_delay=False)

    total_spend = result["spend"].sum()
    total_revenue = result["expected_revenue"].sum()
    blended_roas = total_revenue / max(total_spend, 1)

    with metrics_slot.container(horizontal=True):
        st.metric("Allocated spend", f"${total_spend:,.0f}", border=True)
        st.metric("Expected revenue", f"${total_revenue:,.0f}", border=True)
        st.metric("Blended ROAS", f"{blended_roas:.2f}x", border=True)

    chart_slot.echarts_chart(
        {
            "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
            "dataset": {"source": result[["channel", "spend", "expected_revenue"]]},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value", "axisLabel": {"formatter": "compact"}},
            "legend": {},
            "series": [
                {"type": "bar", "name": "Spend", "encode": {"x": "channel", "y": "spend"}},
                {
                    "type": "bar",
                    "name": "Expected revenue",
                    "encode": {"x": "channel", "y": "expected_revenue"},
                },
            ],
        },
        height=260,
        key=f"chart_{scenario_id}",
        alt=f"Scenario {scenario_id} channel spend versus expected revenue",
    )


@st.fragment
def scenario_a() -> None:
    render_scenario("A", default_budget=150_000)


@st.fragment
def scenario_b() -> None:
    render_scenario("B", default_budget=200_000)


@st.fragment(key="benchmarks")
def benchmark_panel() -> None:
    with st.skeleton(height=250):
        benchmarks = asyncio.run(load_all_benchmarks())
        st.dataframe(
            benchmarks,
            column_config={
                "industry_roas": st.column_config.NumberColumn("Industry ROAS", format="%.2fx"),
            },
            hide_index=True,
            height=250,
            key="benchmarks_table",
            alt="Industry ROAS benchmarks fetched concurrently across marketing channels",
        )


st.title("Media-mix budget allocator")
st.caption("Adjust channel caps without triggering reruns, then optimize each scenario independently.")

col_a, col_b = st.columns(2)
with col_a.container(border=True):
    scenario_a()
with col_b.container(border=True):
    scenario_b()

def refresh_benchmarks() -> None:
    load_all_benchmarks.clear()
    st.rerun("benchmarks")


with st.container(border=True):
    with st.container(horizontal=True, vertical_alignment="center"):
        st.subheader("Channel benchmarks (async)")
        st.button(
            "Refresh benchmarks only",
            icon=":material/refresh:",
            type="tertiary",
            on_click=refresh_benchmarks,
        )
    benchmark_panel()
```

</Collapse>

## Build the example

### Step 1: Buffer constraint sliders with `on_change="ignore"`

In `app.py`, give each constraint slider `on_change="ignore"`:

```python
cap = st.slider(
    f"{channel} max ($)",
    min_value=0,
    max_value=100_000,
    value=40_000,
    step=5_000,
    on_change="ignore",
    key=f"cap_{scenario_id}_{channel}",
)
```

Dragging any of the six sliders updates the browser UI immediately with **zero Python reruns**. When the user clicks **Optimize Scenario A**, Streamlit delivers all six buffered values in one rerun.

<Tip>

**`on_change="ignore"` vs. `st.form`:** Use `st.form` when all inputs belong to one submit block and none of them need to trigger dynamic UI updates while editing. Use `on_change="ignore"` when some inputs must rerun immediately (for example, choosing a channel group that changes which sliders appear) while other sliders stay buffered until a button click.

</Tip>

### Step 2: Cache identical constraint sets

Decorate `optimize_budget` with `@st.cache_data(ttl="15m")` and pass hashable arguments (`int` and `tuple[tuple[str, int], ...]`). Returning to a previously tested constraint set resolves instantaneously from cache without rerunning the solver.

### Step 3: Isolate Scenario A and Scenario B in separate fragments

Wrap `render_scenario("A", ...)` and `render_scenario("B", ...)` in separate `@st.fragment` decorators:

```python
@st.fragment
def scenario_a() -> None:
    render_scenario("A", default_budget=150_000)


@st.fragment
def scenario_b() -> None:
    render_scenario("B", default_budget=200_000)
```

Clicking **Optimize Scenario B** reruns only `scenario_b()`, leaving Scenario A's sliders, metrics, and chart untouched.

### Step 4: Keep layouts stable and informative during slow work

Combine three loading primitives where each fits best:

- **`st.skeleton(height=260)`:** Reserving `metrics_slot` and `chart_slot` *before* `optimize_budget` runs keeps the layout fixed and covers the slots with animated skeletons during slow uncached runs, while cached reruns update in place without flashing.
- **`st.status` and `st.progress`:** Shows live progress inside a collapsible status block when a user explicitly kicks off an uncached optimization.
- **`async def` + `@st.cache_data` + `st.rerun("benchmarks")`:** `@st.cache_data` supports `async def` functions natively (awaited via `asyncio.run(...)`), overlapping concurrent external API calls with `asyncio.gather`. Giving `benchmark_panel` a fragment `key="benchmarks"` lets the outside **Refresh benchmarks only** button call `st.rerun("benchmarks")` in its `on_click` callback to refresh just that panel without rerunning either scenario.

### Step 5: Run the app

```bash
streamlit run app.py
```

Drag several sliders in Scenario A (notice no rerun spinner appears), click **Optimize Scenario A**, and verify Scenario B stays unaffected.
