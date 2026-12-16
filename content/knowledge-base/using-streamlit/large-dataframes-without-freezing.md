---
title: How do I display millions of rows in st.dataframe without freezing the browser?
slug: /knowledge-base/using-streamlit/large-dataframes-without-freezing
description: Display large datasets in Streamlit without freezing the browser using st.dataframe(lazy=True) with Polars LazyFrame or st.pagination with parameterized SQL queries.
keywords: large dataframe, millions of rows, st.dataframe, lazy=True, Polars LazyFrame, st.pagination, SQL pagination, browser freeze, performance
---

# How do I display millions of rows in `st.dataframe` without freezing the browser?

Use [`st.dataframe`](/develop/api-reference/data/st.dataframe)'s built-in **lazy loading** for server-resident or Parquet datasets, and combine [`st.pagination`](/develop/api-reference/widgets/st.pagination) with parameterized SQL for 50M+ row cloud warehouse tables.

## Option 1: Lazy loading (`lazy=True`) for in-memory or Polars `LazyFrame` data

With lazy loading, Streamlit keeps the dataset on the server and streams only the rows currently visible in the user's viewport as they scroll or sort. By default (`lazy=None`), `st.dataframe` enables lazy loading automatically for:

- In-memory pandas, Polars, and `pyarrow.Table` objects with more than **150,000 rows**.
- Polars `LazyFrame` objects (for example from `pl.scan_parquet(...)`) with more than **10,000 rows**.

```python
import polars as pl
import streamlit as st

lf = pl.DataFrame(
    {
        "order_id": pl.arange(1, 200_001, eager=True),
        "region": ["Americas", "EMEA", "APAC", "LATAM"] * 50_000,
        "amount": [99.5, 149.0, 210.25, 64.0] * 50_000,
    }
).lazy()

st.dataframe(lf, lazy=True, hide_index=True, alt="Orders streamed lazily from Polars")
```

When rows load lazily, Streamlit performs column sorting on the server, and client-side search, CSV download, column statistics, `on_select`, and `pandas.Styler` are disabled.

## Option 2: `st.pagination` + SQL for 50M+ row warehouse tables

If your table lives in BigQuery, Snowflake, or PostgreSQL and shouldn't be pulled into app-server memory at all:

1. Filter in SQL using parameterized queries (`WHERE region = :region`) and batch filter changes with `on_change="ignore"` or `st.form`.
2. Fetch one page at a time with `LIMIT :page_size OFFSET :offset` (or keyset pagination `WHERE id < :cursor ORDER BY id DESC LIMIT :page_size` for deep pages).
3. Wrap the page and count queries in `@st.cache_data(ttl=..., refresh_mode="background")` and drive the page number with `st.pagination`.

For complete runnable examples of both patterns, see [Browse and filter large tables without freezing](/develop/tutorials/elements/large-tables-lazy-and-pagination) and [Dataframes](/develop/concepts/design/dataframes#handling-large-datasets).
