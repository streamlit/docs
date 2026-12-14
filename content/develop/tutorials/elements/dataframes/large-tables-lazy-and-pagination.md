---
title: Browse and filter large tables without freezing
slug: /develop/tutorials/elements/large-tables-lazy-and-pagination
description: Keep large Streamlit tables fast and responsive using st.dataframe(lazy=True) with Polars LazyFrame for in-memory and Parquet data, and st.pagination with parameterized SQL and background cache refresh for multi-million-row warehouse tables.
keywords: large tables, lazy loading, Polars LazyFrame, st.dataframe, st.pagination, SQL pagination, keyset pagination, refresh_mode background, on_change ignore, BigQuery, Snowflake, PostgreSQL
---

# Browse and filter large tables without freezing

Sending hundreds of thousands or millions of rows to the browser all at once stalls rendering and wastes memory. Streamlit gives you two complementary patterns depending on where your data lives:

- **Part A — `st.dataframe(lazy=True)` with Polars `LazyFrame`:** Best when your data fits on the app server or lives in local/object-storage Parquet files. Streamlit streams only the visible viewport rows as users scroll and handles sorting on the server.
- **Part B — `st.pagination` with parameterized SQL and background cache refresh:** Best when exploring 50M+ row tables in a cloud warehouse or database (BigQuery, Snowflake, PostgreSQL) where only one page of rows should ever leave the database at a time.

## Applied concepts

- Stream rows on demand with [`st.dataframe(..., lazy=True)`](/develop/api-reference/data/st.dataframe) and a Polars `LazyFrame`.
- Batch filter inputs without unnecessary reruns using `on_change="ignore"` and an explicit **Apply filters** button.
- Cache aggregate KPIs and page queries with [`@st.cache_data(ttl=..., refresh_mode="background")`](/develop/api-reference/caching-and-state/st.cache_data).
- Render [`st.pagination`](/develop/api-reference/widgets/st.pagination) below a table using an `st.empty()` slot so the selected page is known before querying.

## Prerequisites

- This tutorial requires the following Python libraries:

  ```text
  streamlit>=1.68.0
  polars
  pandas
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [Dataframes](/develop/concepts/design/dataframes) and [Optimizing app performance](/develop/concepts/design/performance).

## Part A: Lazy loading a 1M+ row Polars `LazyFrame`

By default (`lazy=None`), `st.dataframe` automatically enables lazy loading for in-memory pandas, Polars, and `pyarrow.Table` objects with more than **150,000 rows**, and for Polars `LazyFrame` objects with more than **10,000 rows**. You can also pass `lazy=True` explicitly.

Create `lazy_table.py` to stream a 1,000,000-row Polars `LazyFrame` straight into `st.dataframe`:

```python
import polars as pl
import streamlit as st

st.set_page_config(page_title="Lazy-loaded table explorer", layout="wide")
st.title("Lazy-loaded Polars table")


@st.cache_resource
def build_lazy_orders(n_rows: int = 1_000_000) -> pl.LazyFrame:
    # In production, replace this with pl.scan_parquet("s3://bucket/orders/*.parquet")
    regions = ["Americas", "EMEA", "APAC", "LATAM"]
    statuses = ["Completed", "Processing", "Refunded"]
    return pl.DataFrame(
        {
            "order_id": pl.arange(1, n_rows + 1, eager=True),
            "region": [regions[i % len(regions)] for i in range(n_rows)],
            "status": [statuses[i % len(statuses)] for i in range(n_rows)],
            "amount": [round(25.0 + (i % 500) * 1.35, 2) for i in range(n_rows)],
        }
    ).lazy()


region = st.segmented_control(
    "Filter region",
    ["All", "Americas", "EMEA", "APAC", "LATAM"],
    default="All",
    required=True,
)

lf = build_lazy_orders()
if region != "All":
    lf = lf.filter(pl.col("region") == region)

st.dataframe(
    lf,
    lazy=True,
    column_config={
        "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
    },
    hide_index=True,
    height=500,
    alt="Lazy-loaded orders table streamed from a Polars LazyFrame",
)
```

### Tradeoffs to keep in mind with `lazy=True`

- **Use `@st.cache_resource` for `LazyFrame` builders:** A Polars `LazyFrame` represents an unevaluated query plan rather than a serializable dataframe, so cache its constructor with `@st.cache_resource` instead of `@st.cache_data`.
- **Server-side sorting works automatically:** Clicking a column header sorts on the server and streams the newly ordered viewport.
- **Browser-side search, CSV download, column statistics, `on_select`, and `pandas.Styler` are disabled:** Those features require all rows in the browser. Filter in Python/Polars (as shown above) or use `st.download_button` for targeted exports.
- **Warehouse tables need SQL pagination:** Unevaluated database dataframes other than Polars `LazyFrame` (such as Snowpark or PySpark) cap previews at 10,000 rows, so use Part B when browsing 50M+ row warehouse tables.

## Part B: Paginating a warehouse table with `st.pagination` and SQL

When your table lives in BigQuery, Snowflake, or PostgreSQL and has tens of millions of rows, keep all filtering, aggregation, and pagination inside the database.

This runnable example uses SQLite so you can test it locally with zero setup. To connect it to BigQuery, Snowflake, or PostgreSQL, swap `sqlite3.connect` for `st.connection(...)` while keeping the exact same caching, `on_change="ignore"`, and `st.pagination` structure.

<Collapse title="Complete code for Part B (paginated_orders.py)" expanded={false}>

```python
import math
from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Paginated warehouse explorer", layout="wide")

DB_PATH = str(Path("orders_warehouse.db").resolve())
PAGE_SIZE = 100


@st.cache_resource
def init_warehouse(db_path: str) -> str:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY,
                region TEXT NOT NULL,
                status TEXT NOT NULL,
                amount REAL NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_region_status ON orders(region, status)"
        )
        count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        if count == 0:
            regions = ["Americas", "EMEA", "APAC", "LATAM"]
            statuses = ["Completed", "Processing", "Refunded"]
            rows = [
                (i, regions[i % 4], statuses[i % 3], round(20.0 + (i % 400) * 2.5, 2))
                for i in range(1, 25_001)
            ]
            conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", rows)
            conn.commit()
    return db_path


@st.cache_data(ttl="10m", refresh_mode="background")
def query_summary(
    db_path: str, region: str, status: str, min_amount: float
) -> dict[str, float]:
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            """
            SELECT COUNT(*), COALESCE(SUM(amount), 0), COALESCE(AVG(amount), 0)
            FROM orders
            WHERE (:region = 'All' OR region = :region)
              AND (:status = 'All' OR status = :status)
              AND amount >= :min_amount
            """,
            {"region": region, "status": status, "min_amount": min_amount},
        ).fetchone()
    return {"total_rows": int(row[0]), "total_revenue": float(row[1]), "avg_order": float(row[2])}


@st.cache_data(ttl="10m", refresh_mode="background")
def query_page(
    db_path: str,
    region: str,
    status: str,
    min_amount: float,
    page: int,
    page_size: int,
) -> pd.DataFrame:
    offset = (page - 1) * page_size
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT order_id, region, status, amount
            FROM orders
            WHERE (:region = 'All' OR region = :region)
              AND (:status = 'All' OR status = :status)
              AND amount >= :min_amount
            ORDER BY order_id DESC
            LIMIT :limit OFFSET :offset
            """,
            conn,
            params={
                "region": region,
                "status": status,
                "min_amount": min_amount,
                "limit": page_size,
                "offset": offset,
            },
        )


db = init_warehouse(DB_PATH)

st.title("Warehouse orders explorer")
st.caption("Adjust multiple filters without triggering queries, then click Apply filters.")

st.session_state.setdefault(
    "applied_filters", {"region": "All", "status": "All", "min_amount": 0.0}
)


def apply_filters() -> None:
    st.session_state.applied_filters = {
        "region": st.session_state.filter_region,
        "status": st.session_state.filter_status,
        "min_amount": float(st.session_state.filter_min_amount),
    }
    st.session_state.orders_page = 1


# Buffer filter inputs in the browser with on_change="ignore"
with st.container(horizontal=True, vertical_alignment="bottom"):
    st.selectbox(
        "Region",
        ["All", "Americas", "EMEA", "APAC", "LATAM"],
        on_change="ignore",
        key="filter_region",
    )
    st.selectbox(
        "Status",
        ["All", "Completed", "Processing", "Refunded"],
        on_change="ignore",
        key="filter_status",
    )
    st.number_input(
        "Minimum amount ($)",
        min_value=0.0,
        max_value=2000.0,
        value=0.0,
        step=50.0,
        on_change="ignore",
        key="filter_min_amount",
    )
    st.button(
        "Apply filters",
        type="primary",
        icon=":material/filter_list:",
        on_click=apply_filters,
    )

active = st.session_state.applied_filters
summary = query_summary(db, active["region"], active["status"], active["min_amount"])

with st.grid(3, gap="medium"):
    st.metric("Matching orders", f"{summary['total_rows']:,}", border=True, height="stretch")
    st.metric("Total revenue", f"${summary['total_revenue']:,.0f}", border=True, height="stretch")
    st.metric("Average order", f"${summary['avg_order']:,.2f}", border=True, height="stretch")

total_pages = max(1, math.ceil(summary["total_rows"] / PAGE_SIZE))

# Reserve the table slot above st.pagination so the page number is known before querying
table_slot = st.empty()

with st.container(horizontal=True, vertical_alignment="center"):
    page = st.pagination(total_pages, key="orders_page")
    st.caption(f"Page {page:,} of {total_pages:,} ({PAGE_SIZE} rows per page)")

page_df = query_page(
    db,
    active["region"],
    active["status"],
    active["min_amount"],
    page,
    PAGE_SIZE,
)

table_slot.dataframe(
    page_df,
    column_config={
        "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
    },
    hide_index=True,
    height=460,
    alt="Current page of filtered warehouse orders",
)
```

</Collapse>

### Why this warehouse pattern scales

1. **Zero redundant warehouse scans while adjusting filters:** Setting `on_change="ignore"` on the filter widgets lets users change region, status, and minimum amount in the browser with zero reruns. Only clicking **Apply filters** commits `st.session_state.applied_filters` and resets `orders_page` to `1`.
2. **Stale-while-revalidate caching:** `@st.cache_data(ttl="10m", refresh_mode="background")` serves repeat filter states instantly and refreshes expired entries in the background without blocking users on a slow scan.
3. **Pagination below the table without extra reruns:** Reserving `table_slot = st.empty()` above `st.pagination` lets you read `page` first, query only that page's 100 rows with parameterized SQL, and fill `table_slot.dataframe(...)`.

<Tip>

**Deep pagination on 50M+ row tables:** High `OFFSET` values still require the database to scan skipped rows. For deep browsing on massive tables, replace `OFFSET` with keyset (cursor) pagination using an indexed column:

```sql
SELECT order_id, region, status, amount
FROM orders
WHERE order_id < :last_seen_order_id
ORDER BY order_id DESC
LIMIT :limit
```

</Tip>

Run either app with:

```bash
streamlit run lazy_table.py
# or
streamlit run paginated_orders.py
```
