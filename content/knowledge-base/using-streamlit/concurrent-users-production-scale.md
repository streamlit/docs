---
title: How many concurrent users can a Streamlit app handle in production?
slug: /knowledge-base/using-streamlit/concurrent-users-production-scale
description: Understand practical Streamlit concurrency per process, horizontal scaling with sticky sessions, background cache refresh, cache memory budgets, parallel fragments, and streamlit[performance].
keywords: concurrent users, production scale, horizontal scaling, sticky sessions, load balancer, refresh_mode background, maxCacheDataSize, max_size, parallel fragments, streamlit performance, uvicorn
---

# How many concurrent users can a Streamlit app handle in production?

A well-cached, I/O-bound Streamlit process can serve dozens to hundreds of concurrent users, and you can scale to thousands of concurrent users by running multiple replicas behind a load balancer with **sticky sessions** (session affinity) enabled.

Actual per-process concurrency depends on what your app does on each interaction:

- **Shared, cached read workloads** (dashboards backed by `@st.cache_data` and lightweight per-user filtering) scale well on a single process because users share cached results instead of repeating warehouse queries.
- **Heavy CPU or large per-session memory workloads** (in-process ML inference or multi-hundred-MB dataframes stored per user in `st.session_state`) hit CPU or RAM limits much earlier and benefit from horizontal scaling or offloading compute to a warehouse or separate service.

## Key levers for production concurrency

1. **Serve stale while refreshing in the background:** Pair `ttl` with `refresh_mode="background"` on [`@st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data) so an expired cache entry never stalls dozens of users behind a slow query. Bound cache growth with `max_entries`, per-function `max_size`, or the server-wide [`server.maxCacheDataSize`](/develop/api-reference/configuration/config.toml#server) option (which limits total serialized bytes across in-memory `@st.cache_data` entries).
2. **Overlap slow independent queries:** Use [`@st.fragment(parallel=True)`](/develop/api-reference/execution-flow/st.fragment) with [`st.skeleton`](/develop/api-reference/status/st.skeleton) so independent cards load concurrently during full-app reruns instead of sequentially.
3. **Install faster server extras:** Install `pip install "streamlit[performance]"` to add `httptools` and `uvloop` for faster HTTP parsing and event-loop handling in Streamlit's Uvicorn server.
4. **Scale horizontally with sticky sessions:** Run multiple container replicas behind Nginx, Envoy, AWS ALB, or Kubernetes Ingress with cookie-based sticky sessions so each browser's WebSocket connection stays pinned to the replica holding its `st.session_state`.
5. **Consider managed platforms:** Managed hosts such as [Streamlit in Snowflake](/deploy/snowflake) and Databricks Apps handle container scaling, authentication, and data-platform connectivity for you.

```python
import pandas as pd
import streamlit as st


@st.cache_data(ttl="10m", refresh_mode="background", max_entries=50)
def load_kpis(region: str) -> pd.DataFrame:
    return pd.DataFrame({"region": [region], "revenue": [1_250_000], "orders": [4_120]})


@st.fragment(parallel=True)
def kpi_section(region: str) -> None:
    df = load_kpis(region)
    st.metric("Revenue", f"${df['revenue'].iloc[0]:,.0f}", border=True)


region = st.segmented_control(
    "Region", ["Americas", "EMEA", "APAC"], default="Americas", required=True
)
with st.skeleton(height=110):
    kpi_section(region)
```

For sizing guidance, memory budgets, sticky-session configurations for Nginx, Kubernetes Ingress, and AWS ALB, and operational checklists, see [Scaling and production deployment](/deploy/concepts/production-scaling), [Optimizing app performance](/develop/concepts/design/performance), and [Deploy Streamlit using Kubernetes](/deploy/tutorials/kubernetes).
