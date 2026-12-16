---
title: Build interactive pivot tables with streamlit-pivot
slug: /develop/tutorials/elements/interactive-pivot-tables
description: Build multi-dimensional pivot tables and Power BI-style matrix views in Streamlit using the official streamlit-pivot component with hierarchical rows, subtotals, date hierarchies, conditional formatting, drill-down, Excel export, and @st.fragment scoping.
keywords: pivot table, streamlit-pivot, st_pivot_table, grouped tables, matrix visual, subtotals, hierarchical rows, drill-down, conditional formatting, Excel export, show values as, st.fragment, Power BI matrix
---

# Build interactive pivot tables with `streamlit-pivot`

When your app needs multi-dimensional pivoting, collapsible row groups, subtotals, drag-and-drop field configuration, or formatted Excel exports—similar to Excel PivotTables or Power BI matrix visuals—use the official [`streamlit-pivot`](https://github.com/streamlit/streamlit-pivot-table) package from the Streamlit team.

Built on [Streamlit Components v2](/develop/concepts/custom-components/components-v2), `streamlit-pivot` renders natively inside your page (no iframe), follows your Streamlit theme (including dark mode), and supports server-side pre-aggregation for large datasets.

In this tutorial, you'll build a regional sales pivot explorer with hierarchical rows, quarterly date grouping, conditional formatting, period-over-period comparisons, inline drill-down, viewer lock mode, and `@st.fragment` rerun scoping.

## Applied concepts

- Install and configure `st_pivot_table` from `streamlit-pivot` with multi-dimensional `rows`, `columns`, `values`, and per-measure `aggregation`.
- Toggle between compact tree views (`row_layout="hierarchy"`) and classic multi-column layouts (`row_layout="table"`) with subtotals and grand totals.
- Group typed date columns automatically with `date_grains` and transform measures with `show_values_as` (`"raw"`, `"pct_of_total"`, `"running_total"`, `"diff_from_prev"`).
- Apply `number_format`, `conditional_formatting` (data bars and diverging color scales), theme-aware `style` presets, and formatted `.xlsx`/`.csv` exports.
- Scope pivot interactions to an [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) and react to cell clicks with `on_cell_click`.

## Prerequisites

- This tutorial requires the following Python packages (`streamlit-pivot` itself supports Python 3.10+ and Streamlit 1.51+):

  ```text
  streamlit>=1.68.0
  streamlit-pivot
  pandas
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [Dataframes](/develop/concepts/design/dataframes) and [Fragments](/develop/concepts/architecture/fragments).

## Summary

You'll build a single-file app (`app.py`) where analysts can:

1. Switch between a compact indented tree (`row_layout="hierarchy"`) and classic pivot columns (`row_layout="table"`).
2. Change how Revenue is displayed (**Raw sum**, **% of grand total**, **Running total**, or **QoQ change**) without recomputing source data.
3. Drag and drop fields, sort, filter, expand/collapse row groups, click any cell to inspect underlying source records in the inline drill-down panel, or export a formatted `.xlsx` workbook—all scoped inside `@st.fragment` so the rest of the page stays untouched.
4. Flip **Viewer mode (locked)** (`locked=True`) to keep sorting, filtering, drill-down, and exports enabled while preventing viewers from altering the pivot structure.

<Collapse title="Complete code" expanded={false}>

`app.py`:

```python
import pandas as pd
import streamlit as st
from streamlit_pivot import st_pivot_table

st.set_page_config(page_title="Interactive pivot table explorer", layout="wide")
st.title("Regional sales pivot explorer")


@st.cache_data
def load_sales_data() -> pd.DataFrame:
    rows = [
        ("Americas", "Cloud", "Compute", "2025-01-15", 145_000, 48_000, 320),
        ("Americas", "Cloud", "Storage", "2025-04-12", 118_000, 41_000, 410),
        ("Americas", "Cloud", "Compute", "2025-07-18", 162_000, 55_000, 355),
        ("Americas", "Cloud", "Storage", "2025-10-09", 131_000, 46_000, 440),
        ("Americas", "Analytics", "BI Suite", "2025-02-20", 98_000, 36_000, 190),
        ("Americas", "Analytics", "BI Suite", "2025-08-14", 112_000, 42_000, 215),
        ("Americas", "Analytics", "Data Sync", "2025-05-03", 64_000, -6_500, 140),
        ("Americas", "Analytics", "Data Sync", "2025-11-22", 79_000, 14_500, 165),
        ("EMEA", "Cloud", "Compute", "2025-01-25", 122_000, 39_000, 280),
        ("EMEA", "Cloud", "Storage", "2025-04-19", 95_000, 31_000, 330),
        ("EMEA", "Cloud", "Compute", "2025-07-28", 138_000, 46_000, 305),
        ("EMEA", "Cloud", "Storage", "2025-10-16", 109_000, 35_000, 360),
        ("EMEA", "Analytics", "BI Suite", "2025-03-11", 84_000, 29_000, 160),
        ("EMEA", "Analytics", "Data Sync", "2025-09-04", 52_000, -4_200, 115),
        ("APAC", "Cloud", "Compute", "2025-02-08", 104_000, 34_000, 245),
        ("APAC", "Cloud", "Storage", "2025-05-21", 88_000, 27_000, 295),
        ("APAC", "Cloud", "Compute", "2025-08-19", 119_000, 41_000, 270),
        ("APAC", "Analytics", "BI Suite", "2025-11-06", 76_000, 25_000, 150),
    ]
    df = pd.DataFrame(
        rows,
        columns=[
            "Region",
            "Category",
            "Product",
            "Order Date",
            "Revenue",
            "Profit",
            "Units",
        ],
    )
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    return df


sales_df = load_sales_data()

with st.container(horizontal=True, vertical_alignment="bottom"):
    row_layout = st.segmented_control(
        "Row layout",
        ["hierarchy", "table"],
        default="hierarchy",
        required=True,
    )
    value_mode = st.selectbox(
        "Show Revenue as",
        ["raw", "pct_of_total", "running_total", "diff_from_prev"],
        format_func={
            "raw": "Raw sum",
            "pct_of_total": "% of grand total",
            "running_total": "Running total",
            "diff_from_prev": "QoQ change",
        }.get,
    )
    locked = st.toggle("Viewer mode (locked)", value=False)


def handle_cell_click() -> None:
    payload = st.session_state["sales_pivot"].get("cell_click")
    st.session_state["selected_cell"] = payload


@st.fragment
def pivot_explorer() -> None:
    st_pivot_table(
        sales_df,
        key="sales_pivot",
        rows=["Region", "Category", "Product"],
        columns=["Order Date"],
        values=["Revenue", "Profit", "Units"],
        aggregation={"Revenue": "sum", "Profit": "sum", "Units": "sum"},
        date_grains={"Order Date": "quarter"},
        row_layout=row_layout,
        show_subtotals=True,
        show_totals=True,
        row_sort={"by": "value", "direction": "desc", "value_field": "Revenue"},
        show_values_as={"Revenue": value_mode},
        number_format={
            "Revenue": "$,.0f",
            "Profit": "$,.0f",
            "Units": ",.0f",
        },
        conditional_formatting=[
            {
                "type": "data_bars",
                "apply_to": ["Revenue"],
                "color": "#1976d2",
                "fill": "gradient",
            },
            {
                "type": "color_scale",
                "apply_to": ["Profit"],
                "min_color": "#e57373",
                "mid_color": "#ffffff",
                "max_color": "#66bb6a",
                "mid_value": 0,
            },
        ],
        style="striped",
        locked=locked,
        enable_drilldown=True,
        export_filename="regional_sales_pivot",
        execution_mode="auto",
        on_cell_click=handle_cell_click,
    )

    if selected := st.session_state.get("selected_cell"):
        filters = selected.get("filters") or {}
        st.caption(
            f"Last clicked: {selected.get('valueField')} = {selected.get('value')} | Filters: {filters}"
        )


pivot_explorer()
```

</Collapse>

## Build the example

### Step 1: Install `streamlit-pivot`

Install the official package alongside Streamlit and pandas:

```bash
pip install streamlit-pivot
```

### Step 2: Load cached data with typed dates

Keep data loading in a cached function (`@st.cache_data`) and parse date columns with `pd.to_datetime`. When a typed date or datetime column is placed on `rows` or `columns`, `st_pivot_table` automatically builds a drillable date hierarchy (`Year -> Quarter -> Month -> Day`) and unlocks period-over-period comparisons such as `"diff_from_prev"` and `"pct_diff_from_prev_year"`.

### Step 3: Wrap `st_pivot_table` in `@st.fragment`

Every toolbar interaction—dragging fields between Rows, Columns, and Values, sorting, filtering, or triggering server-side drill-downs—updates component state. Wrapping the pivot table in `@st.fragment` scopes those reruns to just the pivot section so data loading and other charts on the page do not re-execute:

```python
@st.fragment
def pivot_explorer() -> None:
    st_pivot_table(
        sales_df,
        key="sales_pivot",  # Required: must be unique per pivot table on the page
        rows=["Region", "Category", "Product"],
        columns=["Order Date"],
        values=["Revenue", "Profit", "Units"],
        date_grains={"Order Date": "quarter"},
        row_layout=row_layout,
        show_subtotals=True,
        show_totals=True,
        ...
    )
```

<Tip>

`key` is required on `st_pivot_table` and preserves the user's interactive configuration (field layout, expanded/collapsed groups, sorts, and filters) across reruns. Because `streamlit-pivot` uses Components v2, callbacks such as `on_cell_click` and `on_config_change` take **no arguments**—read updated values from `st.session_state[key]`.

</Tip>

### Step 4: Format values, apply conditional formatting, and enable viewer mode

- **Number and dimension formats:** Pass d3-style patterns in `number_format` (such as `"$,.0f"` or `".1%"`). If you pivot on a numeric dimension like `Year`, pass `dimension_format={"Year": ".0f"}` so years render as `2025` instead of `2,025.00`.
- **Conditional formatting:** Combine `"data_bars"`, `"color_scale"`, and `"threshold"` rules. Anchoring a diverging color scale at `"mid_value": 0` highlights negative profit in red and positive profit in green—and translates directly into native Excel conditional formatting when users export `.xlsx`.
- **Theme-aware presets:** `style="striped"` (along with `"compact"`, `"comfortable"`, `"minimal"`, and `"contrast"`) uses Streamlit CSS tokens (`var(--st-...)`), so light mode, dark mode, and custom themes stay consistent automatically.
- **Locked viewer mode:** Setting `locked=True` prevents end users from modifying rows, columns, values, or aggregations while keeping sorting, filtering, `Show Values As`, drill-down, and Excel/CSV export available.

### Step 5: Handle large datasets with `execution_mode="auto"`

By default (`execution_mode="auto"`), `st_pivot_table` computes aggregations in the browser for small datasets and automatically switches to **server-side pre-aggregation** (`threshold_hybrid`) when a dataset has at least 500,000 rows, an estimated Arrow payload of at least 50 MB, or a large pivot shape (>5,000 visible cells or >10,000 groups). The component also virtualizes grids exceeding 5,000 rendered cells and caches server-side aggregation results per session so display-only changes skip re-aggregation.

You can inspect which execution path ran from `result["perf_metrics"]`:

```python
result = st_pivot_table(
    df,
    key="large_pivot",
    rows=["Region", "Category"],
    columns=["Year"],
    values=["Revenue", "Profit"],
    dimension_format={"Year": ".0f"},
    execution_mode="auto",
)
metrics = (result or {}).get("perf_metrics") or {}
if metrics.get("executionMode") == "threshold_hybrid":
    st.caption(f"Pre-aggregated {metrics['sourceRows']:,} rows on the server.")
```

### Step 6: Run the app

```bash
streamlit run app.py
```

Try switching between **hierarchy** and **table** layouts, changing **Show Revenue as** to **QoQ change**, clicking a cell to open the inline drill-down panel, or opening the toolbar download menu to export a formatted Excel workbook.

For the full API reference—including synthetic (formula) measures, Top N and value filters, custom member grouping, and `values_axis="rows"` income-statement layouts—see the [`streamlit-pivot` README](https://github.com/streamlit/streamlit-pivot-table).
