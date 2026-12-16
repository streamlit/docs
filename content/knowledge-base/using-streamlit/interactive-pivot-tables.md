---
title: How do I build interactive pivot tables and grouped tables in Streamlit?
slug: /knowledge-base/using-streamlit/interactive-pivot-tables
description: Build interactive multi-dimensional pivot tables and grouped tables with subtotals, drill-down, conditional formatting, and Excel export using the official streamlit-pivot package.
keywords: pivot table, grouped table, matrix visual, streamlit-pivot, st_pivot_table, subtotals, hierarchy, drill-down, Excel export, Power BI matrix
---

# How do I build interactive pivot tables and grouped tables in Streamlit?

Use the official [`streamlit-pivot`](https://github.com/streamlit/streamlit-pivot-table) package maintained by the Streamlit team (`pip install streamlit-pivot`). Built on [Components v2](/develop/concepts/custom-components/components-v2), it renders directly inside your page without an iframe, adapts automatically to your Streamlit theme (light, dark, and custom themes), and provides:

- **Multi-dimensional pivoting and grouping:** Drag-and-drop Rows, Columns, Values, and Filters with classic (`row_layout="table"`) or compact indented tree (`row_layout="hierarchy"`) layouts, collapsible row/column groups, and subtotals.
- **BI-grade analytics:** 10 built-in aggregations (`sum`, `avg`, `count`, `count_distinct`, `median`, `percentile_90`, etc.), synthetic formula measures, automatic date hierarchies (`Year -> Quarter -> Month -> Day`), Top N / value filters, and `show_values_as` modes (`pct_of_total`, `running_total`, `rank`, period-over-period comparisons).
- **Drill-down, formatting, and export:** Inline source-record drill-down on cell click, `on_cell_click` / `on_config_change` callbacks, conditional formatting (color scales, data bars, thresholds), viewer lock mode (`locked=True`), and formatted Excel (`.xlsx`), CSV, TSV, and clipboard export.
- **Large dataset support:** Automatic server-side pre-aggregation (`execution_mode="auto"`) and virtualized rendering.

Wrap `st_pivot_table` in [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) so interactive sorting, filtering, and field rearrangement rerun only the pivot table:

```python
import pandas as pd
import streamlit as st
from streamlit_pivot import st_pivot_table

sales = pd.DataFrame(
    {
        "Region": ["Americas", "Americas", "EMEA", "EMEA", "APAC", "APAC"],
        "Category": ["Cloud", "Analytics", "Cloud", "Analytics", "Cloud", "Analytics"],
        "Year": [2025, 2025, 2025, 2026, 2025, 2026],
        "Revenue": [420_000, 180_000, 310_000, 240_000, 260_000, 195_000],
        "Profit": [125_000, 52_000, 91_000, 74_000, 78_000, 61_000],
    }
)


@st.fragment
def pivot_section() -> None:
    st_pivot_table(
        sales,
        key="sales_pivot",
        rows=["Region", "Category"],
        columns=["Year"],
        values=["Revenue", "Profit"],
        aggregation={"Revenue": "sum", "Profit": "sum"},
        row_layout="hierarchy",
        show_totals=True,
        dimension_format={"Year": ".0f"},
        number_format={"Revenue": "$,.0f", "Profit": "$,.0f"},
        style="striped",
        export_filename="sales_pivot",
    )


pivot_section()
```

For a full walkthrough covering quarterly date hierarchies, conditional formatting, `show_values_as`, `on_cell_click`, and server-side pre-aggregation, see [Build interactive pivot tables with `streamlit-pivot`](/develop/tutorials/elements/interactive-pivot-tables).
