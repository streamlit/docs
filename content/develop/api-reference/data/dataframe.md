---
title: st.dataframe
slug: /develop/api-reference/data/st.dataframe
description: st.dataframe displays a dataframe as an interactive table, with sorting, search, column statistics, row selections for cross-filtering, and lazy loading for large data.
keywords: dataframe, table, data, pandas, polars, interactive, display, sort, search, large data, lazy loading, selections, cross-filtering, dashboard
---

<Tip>

Learn more in our [Dataframes](/develop/concepts/design/dataframes) guide and check out our tutorials: [Get dataframe row-selections from users](/develop/tutorials/elements/dataframe-row-selections), [Build an approval and bulk-review queue](/develop/tutorials/elements/dataframe-approval-queue), and [Browse and filter large tables without freezing](/develop/tutorials/elements/large-tables-lazy-and-pagination). For row-level actions, use [`st.column_config.ButtonColumn`](/develop/api-reference/data/st.column_config/st.column_config.buttoncolumn); for paginating multi-million-row warehouse tables that exceed `lazy` loading, combine `st.dataframe` with [`st.pagination`](/develop/api-reference/widgets/st.pagination).

</Tip>

<Autofunction function="streamlit.dataframe" />

## Lazy loading a Polars `LazyFrame`

For large datasets stored in Parquet files or computed with Polars, pass a Polars `LazyFrame` directly to `st.dataframe` with `lazy=True` so Streamlit streams only visible rows and sorts on the server:

```python
import polars as pl
import streamlit as st

lf = pl.DataFrame(
    {
        "order_id": range(1, 20_001),
        "region": ["Americas", "EMEA", "APAC", "LATAM"] * 5_000,
        "amount": [125.50, 89.00, 310.25, 54.75] * 5_000,
    }
).lazy()

st.dataframe(
    lf,
    lazy=True,
    hide_index=True,
    alt="Order records streamed lazily from a Polars LazyFrame",
)
```

## Dataframe selections

<Autofunction function="DataframeState" />

<Autofunction function="DataframeSelectionState" />

## Interactivity

Dataframes displayed with `st.dataframe` are interactive. End users can sort, resize, search, inspect per-column summary statistics from the column header menu, and copy data to their clipboard. For an overview of features, read our [Dataframes](/develop/concepts/design/dataframes#stdataframe-ui-features) guide.

## Configuring columns

You can configure the display and editing behavior of columns in `st.dataframe` and `st.data_editor` via the [Column configuration API](/develop/api-reference/data/st.column_config). We have developed the API to let you add images, charts, and clickable URLs in dataframe and data editor columns. Additionally, you can make individual columns editable, set columns as categorical and specify which options they can take, hide the index of the dataframe, and much more.

<Cloud name="doc-column-config-overview" query="embed_options=disable_scrolling" height="480px" />

<GitHubIssuesHint label="feature:st.dataframe" name="st.dataframe" />
