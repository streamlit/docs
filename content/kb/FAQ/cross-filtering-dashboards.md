---
title: How do I build cross-filtering dashboards in Streamlit?
slug: /knowledge-base/using-streamlit/cross-filtering-dashboards
description: Build interactive cross-filtering dashboards in Streamlit using on_select="rerun" on st.echarts_chart, st.altair_chart, st.plotly_chart, and st.dataframe combined with @st.fragment and bind="query-params".
keywords: cross-filtering, cross-filter dashboard, on_select, st.echarts_chart, st.altair_chart, st.plotly_chart, st.dataframe, st.fragment, bind query-params
---

# How do I build cross-filtering dashboards in Streamlit?

Pass `on_select="rerun"` to [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart), [`st.altair_chart`](/develop/api-reference/charts/st.altair_chart), [`st.plotly_chart`](/develop/api-reference/charts/st.plotly_chart), or [`st.dataframe`](/develop/api-reference/data/st.dataframe), wrap the linked visuals inside an [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) so clicks rerun only that section, and pair global filter widgets with `bind="query-params"` so filtered views can be shared by URL.

For `st.echarts_chart`, pass your dataframe via `dataset.source`, enable selection on the series with `"selectedMode": "single"` or `"multiple"`, and give the chart a stable `key`:

```python
import pandas as pd
import streamlit as st

deals = pd.DataFrame(
    {
        "region": ["Americas", "Americas", "EMEA", "EMEA", "APAC"],
        "account": ["Northwind", "Fabrikam", "Contoso", "Litware", "Adventure"],
        "revenue": [320_000, 410_000, 240_000, 275_000, 195_000],
    }
)

min_rev = st.slider(
    "Minimum revenue ($)",
    0,
    400_000,
    0,
    step=50_000,
    key="min_rev",
    bind="query-params",
)
base = deals[deals["revenue"] >= min_rev]


@st.fragment
def cross_filter_panel() -> None:
    if base.empty:
        st.info("No deals match the current minimum revenue.")
        return

    by_region = base.groupby("region", as_index=False)["revenue"].sum()
    # Include the plotted category labels in the key so positional selections reset
    # when upstream filters change which bars are shown.
    chart_key = f"region_chart_{'_'.join(by_region['region'])}"
    event = st.echarts_chart(
        {
            "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
            "dataset": {"source": by_region},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value"},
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
        alt="Revenue by region; click bars to filter accounts",
    )
    indices = [
        i
        for g in event.selection.selected
        for i in g["data_indices"]
        if i < len(by_region)
    ]
    selected_regions = by_region.iloc[indices]["region"].tolist()
    filtered = base[base["region"].isin(selected_regions)] if selected_regions else base
    st.dataframe(filtered, hide_index=True, alt="Accounts matching the selected regions")


cross_filter_panel()
```

For a complete multi-chart dashboard with URL-bound filters, KPI sparklines, and parallel loading, see [Build a cross-filtered dashboard with ECharts](/develop/tutorials/elements/cross-filtered-echarts-dashboard) and [Build advanced dashboards](/develop/concepts/design/dashboards).
