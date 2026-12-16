---
title: Build a cross-filtered dashboard with ECharts
slug: /develop/tutorials/elements/cross-filtered-echarts-dashboard
description: Build a cross-filtered analytics dashboard in Streamlit using st.echarts_chart selections, URL-bound filters with bind="query-params", st.grid KPI cards, parallel fragments, and st.skeleton.
keywords: ECharts, st.echarts_chart, cross-filtering, on_select, query-params, bind, st.grid, st.metric, parallel fragments, st.skeleton, dashboard tutorial, funnel chart
---

# Build a cross-filtered dashboard with ECharts

Interactive dashboards let viewers click a bar or funnel stage to filter sibling charts and detail tables, then copy the browser URL to share that exact view with teammates.

In this tutorial, you'll build a sales analytics dashboard with [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart) (powered by Apache ECharts 6.1), URL-bound filters, responsive [`st.grid`](/develop/api-reference/layout/st.grid) KPI cards, layout-first loading with [`@st.fragment(parallel=True)`](/develop/api-reference/execution-flow/st.fragment) and [`st.skeleton`](/develop/api-reference/status/st.skeleton), and accessible `alt=` names on every visual.

## Applied concepts

- Pass dataframes to `st.echarts_chart` through `dataset.source` and format tooltips without JavaScript using `tooltip.valueFormatter`.
- Enable cross-filtering with `on_select="rerun"`, `selectedMode`, and a stable `key`.
- Bind top-bar filters to the browser URL with `bind="query-params"` so every filtered view is shareable.
- Lay out KPI sparkline cards with `st.grid` and `st.metric(chart_data=...)`.
- Load independent dashboard sections concurrently with `@st.fragment(parallel=True)` and `st.skeleton`.

## Prerequisites

- This tutorial requires the following Python libraries:

  ```text
  streamlit>=1.68.0
  pandas
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [Build advanced dashboards](/develop/concepts/design/dashboards) and [Choosing and using charts](/develop/concepts/design/charts).

## Summary

You'll build a product and sales analytics dashboard with:

1. A global filter bar (`Quarter` and `Regions`) bound to the URL with `bind="query-params"` and a **Reset** callback.
2. A four-card KPI row laid out with `st.grid(4)` showing total revenue, deals won, average deal size, and active regions with inline sparklines.
3. A layout-first parallel funnel card (`@st.fragment(parallel=True)` inside `with st.skeleton(height=300)`) showing pipeline conversion stages.
4. A cross-filtered fragment where clicking a bar in the regional revenue `st.echarts_chart` filters both the quarterly revenue trend chart and the deal-level `st.dataframe` beside it.

<Collapse title="Complete code" expanded={false}>

`app.py`:

```python
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Sales analytics dashboard", layout="wide")

REGIONS = ["Americas", "EMEA", "APAC", "LATAM"]
QUARTERS = ["All", "Q1", "Q2", "Q3", "Q4"]


@st.cache_data(ttl="15m")
def load_deals() -> pd.DataFrame:
    rows = [
        ("Americas", "Q1", "Northwind", 320_000, "Enterprise", 18),
        ("Americas", "Q2", "Fabrikam", 410_000, "Enterprise", 22),
        ("Americas", "Q3", "Alpine", 285_000, "Mid-market", 16),
        ("Americas", "Q4", "Coho", 490_000, "Enterprise", 25),
        ("EMEA", "Q1", "Contoso", 240_000, "Enterprise", 14),
        ("EMEA", "Q2", "Litware", 275_000, "Mid-market", 15),
        ("EMEA", "Q3", "BlueYonder", 310_000, "Enterprise", 19),
        ("EMEA", "Q4", "Margie", 355_000, "Enterprise", 21),
        ("APAC", "Q1", "Adventure", 195_000, "Mid-market", 11),
        ("APAC", "Q2", "Tailspin", 230_000, "Enterprise", 13),
        ("APAC", "Q3", "Woodgrove", 265_000, "Enterprise", 15),
        ("APAC", "Q4", "Trey", 305_000, "Enterprise", 17),
        ("LATAM", "Q1", "Proseware", 110_000, "Mid-market", 8),
        ("LATAM", "Q2", "Lucerne", 145_000, "Mid-market", 9),
        ("LATAM", "Q3", "FourthCoffee", 160_000, "Mid-market", 10),
        ("LATAM", "Q4", "GraphicDesign", 190_000, "Enterprise", 12),
    ]
    return pd.DataFrame(
        rows, columns=["region", "quarter", "account", "revenue", "segment", "deals"]
    )


@st.cache_data(ttl="15m")
def load_funnel(quarter: str, regions: tuple[str, ...]) -> pd.DataFrame:
    deals = load_deals()
    if quarter != "All":
        deals = deals[deals["quarter"] == quarter]
    if regions:
        deals = deals[deals["region"].isin(regions)]
    won = int(deals["deals"].sum())
    return pd.DataFrame(
        {
            "stage": [
                "Qualified leads",
                "Demos completed",
                "Proposals sent",
                "Closed won",
            ],
            "count": [
                max(won * 5, 1),
                max(won * 3, 1),
                max(int(won * 1.7), 1),
                won,
            ],
        }
    )


def reset_filters() -> None:
    st.session_state.quarter = "All"
    st.session_state.regions = []


with st.container(horizontal=True, vertical_alignment="center"):
    st.title("Sales analytics", anchor=False)
    st.button(
        "Reset filters",
        icon=":material/restart_alt:",
        type="tertiary",
        on_click=reset_filters,
    )

with st.container(horizontal=True, vertical_alignment="center"):
    quarter = st.segmented_control(
        "Quarter",
        QUARTERS,
        default="All",
        required=True,
        key="quarter",
        bind="query-params",
        label_visibility="collapsed",
    )
    regions = st.pills(
        "Regions",
        REGIONS,
        selection_mode="multi",
        key="regions",
        bind="query-params",
        label_visibility="collapsed",
    )

deals = load_deals()
if quarter != "All":
    deals = deals[deals["quarter"] == quarter]
if regions:
    deals = deals[deals["region"].isin(regions)]

if deals.empty:
    st.info("No deals match the selected filters.")
    st.stop()

quarterly_rev = deals.groupby("quarter")["revenue"].sum().tolist()
quarterly_deals = deals.groupby("quarter")["deals"].sum().tolist()
total_rev = deals["revenue"].sum()
total_deals = int(deals["deals"].sum())
avg_deal = total_rev / max(total_deals, 1)

with st.grid(4, gap="medium"):
    st.metric(
        "Total revenue",
        f"${total_rev / 1_000_000:.2f}M",
        "+14% YoY",
        chart_data=quarterly_rev,
        border=True,
        height="stretch",
    )
    st.metric(
        "Deals won",
        f"{total_deals:,}",
        "+9% YoY",
        chart_data=quarterly_deals,
        chart_type="bar",
        border=True,
        height="stretch",
    )
    st.metric(
        "Average deal size",
        f"${avg_deal:,.0f}",
        "+4% YoY",
        border=True,
        height="stretch",
    )
    st.metric(
        "Active regions",
        f"{deals['region'].nunique()}",
        border=True,
        height="stretch",
    )


@st.fragment(parallel=True)
def funnel_panel(selected_quarter: str, selected_regions: tuple[str, ...]) -> None:
    funnel_df = load_funnel(selected_quarter, selected_regions)
    st.echarts_chart(
        {
            "tooltip": {"trigger": "item", "formatter": "{b}: {c}"},
            "dataset": {"source": funnel_df},
            "series": [
                {
                    "type": "funnel",
                    "left": "10%",
                    "width": "80%",
                    "sort": "descending",
                    "encode": {"itemName": "stage", "value": "count"},
                }
            ],
        },
        height=300,
        alt="Sales pipeline conversion funnel from qualified leads to closed won deals",
    )


@st.fragment
def cross_filtered_section(base_deals: pd.DataFrame) -> None:
    by_region = (
        base_deals.groupby("region", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )

    chart_col, detail_col = st.columns([1, 1])
    # Include the plotted region labels in the key so positional selections reset
    # whenever upstream filters change which bars appear or their order.
    chart_key = f"region_bar_chart_{'_'.join(by_region['region'])}"
    with chart_col.container(border=True, height="stretch"):
        st.markdown("**Revenue by region**")
        st.caption("Click one or more bars to cross-filter the trend and accounts table.")
        event = st.echarts_chart(
            {
                "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
                "dataset": {"source": by_region},
                "xAxis": {"type": "category"},
                "yAxis": {"type": "value", "axisLabel": {"formatter": "compact"}},
                "series": [
                    {
                        "type": "bar",
                        "selectedMode": "multiple",
                        "encode": {"x": "region", "y": "revenue"},
                    }
                ],
            },
            on_select="rerun",
            key=chart_key,
            height=300,
            alt="Total revenue by region; click bars to filter accounts and trend",
        )

    selected_indices = [
        idx
        for group in event.selection.selected
        for idx in group["data_indices"]
        if idx < len(by_region)
    ]
    selected_regions = by_region.iloc[selected_indices]["region"].tolist()
    filtered = (
        base_deals[base_deals["region"].isin(selected_regions)]
        if selected_regions
        else base_deals
    )

    with detail_col.container(border=True, height="stretch"):
        label = ", ".join(selected_regions) if selected_regions else "All filtered regions"
        st.markdown(f"**Quarterly trend — {label}**")
        by_quarter = (
            filtered.groupby("quarter", as_index=False)["revenue"].sum()
        )
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
                "dataset": {"source": by_quarter},
                "xAxis": {"type": "category"},
                "yAxis": {"type": "value", "axisLabel": {"formatter": "compact"}},
                "series": [
                    {
                        "type": "line",
                        "smooth": True,
                        "encode": {"x": "quarter", "y": "revenue"},
                    }
                ],
            },
            height=300,
            alt=f"Quarterly revenue trend for {label}",
        )

    with st.container(border=True):
        st.markdown(f"**Accounts ({len(filtered)})**")
        st.dataframe(
            filtered[["region", "quarter", "account", "segment", "revenue", "deals"]],
            column_config={
                "revenue": st.column_config.NumberColumn("Revenue", format="$%.0f"),
            },
            hide_index=True,
            alt=f"Account deals for {label}",
        )


cross_filtered_section(deals)

with st.container(border=True):
    st.markdown("**Pipeline conversion funnel**")
    with st.skeleton(height=300):
        funnel_panel(quarter, tuple(regions))
```

</Collapse>

## Build the example

### Step 1: Add URL-bound global filters

In `your-repository`, create `app.py` and add the dataset loader and top filter bar. Setting `bind="query-params"` alongside `key=` keeps the browser URL synchronized with the active filters automatically — no manual `st.query_params` plumbing needed:

```python
def reset_filters() -> None:
    st.session_state.quarter = "All"
    st.session_state.regions = []


with st.container(horizontal=True, vertical_alignment="center"):
    quarter = st.segmented_control(
        "Quarter",
        QUARTERS,
        default="All",
        required=True,
        key="quarter",
        bind="query-params",
        label_visibility="collapsed",
    )
    regions = st.pills(
        "Regions",
        REGIONS,
        selection_mode="multi",
        key="regions",
        bind="query-params",
        label_visibility="collapsed",
    )
```

When a viewer selects `Q4` and `EMEA`, the URL updates to `?quarter=Q4&regions=EMEA`. Anyone opening that link lands on the exact same filtered dashboard. Clicking **Reset filters** updates Session State in the callback and clears the bound query parameters.

### Step 2: Build the KPI grid with sparklines

Use [`st.grid(4)`](/develop/api-reference/layout/st.grid) with `border=True` and `height="stretch"` on each [`st.metric`](/develop/api-reference/data/st.metric) so all four cards line up cleanly even when only some include `chart_data` sparklines or deltas.

### Step 3: Wire chart-to-chart and chart-to-table cross-filtering

Put the clickable bar chart, sibling trend chart, and detail table inside one `@st.fragment` so clicking a bar reruns only that section:

1. Pass the aggregated dataframe to `st.echarts_chart` via `"dataset": {"source": by_region}` so Streamlit transfers it over Apache Arrow and enables the chart toolbar's **Show data** table.
2. Add `"selectedMode": "multiple"` on the bar series, pass `on_select="rerun"`, and key the chart by the ordered category labels (`f"region_bar_chart_{'_'.join(by_region['region'])}"`) so selections persist while the plotted bars stay the same and reset cleanly if upstream filters change which bars appear.
3. Read `event.selection.selected` to map `data_indices` back to `by_region.iloc[selected_indices]["region"]` and filter both the quarterly line chart and the accounts `st.dataframe`.
4. Format tooltip and axis numbers without JavaScript using Streamlit formats (`"valueFormatter": "dollar"`, `"formatter": "compact"`).

### Step 4: Load independent visuals layout-first with parallel fragments and skeletons

Wrap the pipeline funnel chart inside `@st.fragment(parallel=True)` and call it inside `with st.skeleton(height=300):` (matching the chart's `height=300`). The card frame and title appear immediately, the skeleton holds the exact chart height while data loads, and on cached reruns the chart updates in place without flashing the skeleton.

Passing the funnel DataFrame through `dataset.source` with `encode: {"itemName": "stage", "value": "count"}` keeps Apache Arrow transfer, the chart toolbar's **Show data** table, and Agent API table reporting enabled.

### Step 5: Run and share a filtered view

Start the app:

```bash
streamlit run app.py
```

Try selecting a quarter, clicking two bars in **Revenue by region**, and copying the URL into a new browser tab to verify the filter state restores automatically.
