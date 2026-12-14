---
title: Add an AI analyst to a KPI dashboard
slug: /develop/tutorials/chat-and-llm-apps/ai-analyst-dashboard-panel
description: Add a context-aware AI analyst side drawer to a Streamlit KPI dashboard using @st.dialog(position="right"), st.chat_input, st.chat_message, st.write_stream, st.status(type="step"), and inline st.echarts_chart visuals backed by the dashboard's own cached queries.
keywords: AI analyst, dashboard chat, st.dialog, side drawer, st.chat_input, st.chat_message, st.write_stream, st.status, st.echarts_chart, KPI dashboard, LLM tutorial
---

# Add an AI analyst to a KPI dashboard

Embedding an AI analyst directly inside a KPI dashboard lets viewers ask follow-up questions about the exact slice of data on screen — without switching tools or risking mismatched numbers.

The key architectural rule is simple: **share the dashboard's active filters and `@st.cache_data` query functions with the analyst's tools.** When the analyst calls the same cached functions that power your KPIs and charts, every answer and inline visual matches the dashboard 1:1.

## Applied concepts

- Open an on-demand AI analyst side drawer with [`@st.dialog("AI analyst", position="right", width="large")`](/develop/api-reference/execution-flow/st.dialog) (or a toggleable side column).
- Build a conversational UI inside the drawer with [`st.chat_input`](/develop/api-reference/chat/st.chat_input), [`st.chat_message`](/develop/api-reference/chat/st.chat_message), and [`st.write_stream`](/develop/api-reference/write-magic/st.write_stream).
- Show tool-call steps with nested [`st.status(..., type="compact")`](/develop/api-reference/status/st.status) and `st.status(..., type="step")` containers.
- Store inline [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart) options in message history so charts replay cleanly across reruns.

## Prerequisites

- This tutorial requires the following Python libraries:

  ```text
  streamlit>=1.68.0
  pandas
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [Build advanced dashboards](/develop/concepts/design/dashboards) and [Build a basic chat app](/develop/tutorials/chat-and-llm-apps/build-conversational-apps).

## Summary

You'll build a runnable KPI dashboard with Region and Quarter filters plus an **Ask AI analyst** button that opens a right-hand drawer pre-seeded with the active filter context. To keep the tutorial runnable with zero API keys, the analyst uses a deterministic local tool-calling function over the dashboard's cached queries — and Step 4 shows how to swap in OpenAI, Anthropic, or Snowflake Cortex.

<Collapse title="Complete code" expanded={false}>

`app.py`:

```python
import time
import uuid
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Revenue dashboard with AI analyst", layout="wide")

REGIONS = ["All", "Americas", "EMEA", "APAC"]
QUARTERS = ["All", "Q1", "Q2", "Q3", "Q4"]


@st.cache_data(ttl="15m")
def load_sales_data() -> pd.DataFrame:
    rows = [
        ("Americas", "Q1", "Cloud", 410_000, 120_000),
        ("Americas", "Q2", "Cloud", 465_000, 138_000),
        ("Americas", "Q3", "Data", 390_000, 115_000),
        ("Americas", "Q4", "AI", 540_000, 162_000),
        ("EMEA", "Q1", "Cloud", 280_000, 82_000),
        ("EMEA", "Q2", "Data", 315_000, 94_000),
        ("EMEA", "Q3", "Data", 260_000, 74_000),
        ("EMEA", "Q4", "AI", 355_000, 108_000),
        ("APAC", "Q1", "Cloud", 210_000, 61_000),
        ("APAC", "Q2", "Cloud", 245_000, 72_000),
        ("APAC", "Q3", "AI", 275_000, 84_000),
        ("APAC", "Q4", "AI", 330_000, 102_000),
    ]
    return pd.DataFrame(
        rows, columns=["region", "quarter", "product", "revenue", "margin"]
    )


def get_filtered_sales(region: str, quarter: str) -> pd.DataFrame:
    """Shared filter helper used by both the dashboard and the AI analyst."""
    df = load_sales_data()
    if region != "All":
        df = df[df["region"] == region]
    if quarter != "All":
        df = df[df["quarter"] == quarter]
    return df


def build_product_chart(df: pd.DataFrame) -> dict[str, object]:
    by_product = (
        df.groupby("product", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )
    return {
        "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
        "dataset": {"source": by_product},
        "xAxis": {"type": "category"},
        "yAxis": {"type": "value", "axisLabel": {"formatter": "compact"}},
        "series": [{"type": "bar", "encode": {"x": "product", "y": "revenue"}}],
    }


def run_analyst_tools(
    question: str, region: str, quarter: str, thinking_status
) -> tuple[list[dict[str, str]], str, dict[str, object] | None, str]:
    """Execute the same cached query functions as the dashboard while reporting live steps."""
    steps: list[dict[str, str]] = []

    with thinking_status.status("Read active dashboard filters", type="step"):
        df = get_filtered_sales(region, quarter)
        detail = f"Using `region={region}` and `quarter={quarter}` ({len(df)} matching rows)."
        st.markdown(detail)
        steps.append({"label": "Read active dashboard filters", "detail": detail})

    with thinking_status.status("Query cached KPI aggregates", type="step"):
        total_rev = df["revenue"].sum()
        total_margin = df["margin"].sum()
        margin_pct = (total_margin / total_rev * 100) if total_rev else 0.0
        top_product = df.groupby("product")["revenue"].sum().idxmax()
        top_product_rev = df.groupby("product")["revenue"].sum().max()
        detail = (
            f"Computed total revenue `${total_rev:,.0f}`, margin `${total_margin:,.0f}` "
            f"(`{margin_pct:.1f}%`), and top product `{top_product}`."
        )
        st.markdown(detail)
        steps.append({"label": "Query cached KPI aggregates", "detail": detail})

    lower_q = question.lower()
    chart = None
    chart_alt = ""
    if "product" in lower_q or "chart" in lower_q or "breakdown" in lower_q:
        with thinking_status.status("Generate inline product chart", type="step"):
            chart = build_product_chart(df)
            chart_alt = f"Revenue breakdown by product for region={region}, quarter={quarter}"
            detail = "Built an ECharts bar breakdown from the filtered cached dataframe."
            st.markdown(detail)
            steps.append({"label": "Generate inline product chart", "detail": detail})

    answer = (
        f"For **Region: {region}** and **Quarter: {quarter}**, total revenue is "
        f"**${total_rev:,.0f}** with a **{margin_pct:.1f}%** gross margin "
        f"(${total_margin:,.0f}). The leading product line is **{top_product}** "
        f"at **${top_product_rev:,.0f}**."
    )
    return steps, answer, chart, chart_alt


def stream_text(text: str):
    for token in text.split(" "):
        yield token + " "
        time.sleep(0.015)


st.session_state.setdefault("analyst_messages", [])


@st.dialog("AI analyst", position="right", width="large")
def ai_analyst_drawer(region: str, quarter: str) -> None:
    st.caption(f"Context synced with dashboard · Region: **{region}** · Quarter: **{quarter}**")

    # Inside @st.dialog, st.chat_input renders inline, so render messages into a
    # container above it so new turns appear above the input box.
    messages_container = st.container(height=420)
    with messages_container:
        for msg in st.session_state.analyst_messages:
            with st.chat_message(msg["role"]):
                if steps := msg.get("steps"):
                    with st.status(
                        f"Completed {len(steps)} analysis steps",
                        type="compact",
                        state="complete",
                    ):
                        for step in steps:
                            with st.status(step["label"], type="step", state="complete"):
                                st.markdown(step["detail"])
                st.markdown(msg["content"])
                if chart := msg.get("chart"):
                    st.echarts_chart(
                        chart,
                        height=220,
                        alt=msg["chart_alt"],
                        key=f"analyst_chart_{msg['id']}",
                    )

    prompt = st.chat_input(
        "Ask about revenue, margin, or type 'product breakdown chart'",
        submit_mode="stop",
        key="analyst_chat_input",
    )
    if prompt:
        st.session_state.analyst_messages.append(
            {"id": uuid.uuid4().hex, "role": "user", "content": prompt}
        )
        with messages_container:
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                thinking = st.status(
                    ":shimmer[Analyzing filtered data]",
                    type="compact",
                    expanded=True,
                )
                steps, answer, chart, chart_alt = run_analyst_tools(
                    prompt, region, quarter, thinking
                )
                thinking.update(
                    label=f"Completed {len(steps)} analysis steps",
                    state="complete",
                    expanded=False,
                )

                streamed = st.write_stream(stream_text(answer), cursor=":primary[▍]")
                msg_id = uuid.uuid4().hex
                if chart:
                    st.echarts_chart(
                        chart,
                        height=220,
                        alt=chart_alt,
                        key=f"analyst_chart_{msg_id}",
                    )

        st.session_state.analyst_messages.append(
            {
                "id": msg_id,
                "role": "assistant",
                "content": streamed,
                "steps": steps,
                "chart": chart,
                "chart_alt": chart_alt,
            }
        )


with st.container(horizontal=True, vertical_alignment="center"):
    st.title("Revenue KPI dashboard", anchor=False)
    ask_ai = st.button(
        "Ask AI analyst",
        type="primary",
        icon=":material/auto_awesome:",
        key="open_ai_analyst",
    )

with st.container(horizontal=True, vertical_alignment="center"):
    region = st.segmented_control(
        "Region",
        REGIONS,
        default="All",
        required=True,
        key="dash_region",
        bind="query-params",
        label_visibility="collapsed",
    )
    quarter = st.segmented_control(
        "Quarter",
        QUARTERS,
        default="All",
        required=True,
        key="dash_quarter",
        bind="query-params",
        label_visibility="collapsed",
    )

filtered = get_filtered_sales(region, quarter)
total_rev = filtered["revenue"].sum()
total_margin = filtered["margin"].sum()
margin_pct = (total_margin / total_rev * 100) if total_rev else 0.0

with st.grid(3, gap="medium"):
    st.metric("Revenue", f"${total_rev:,.0f}", border=True, height="stretch")
    st.metric("Gross margin", f"${total_margin:,.0f}", border=True, height="stretch")
    st.metric("Margin rate", f"{margin_pct:.1f}%", border=True, height="stretch")

with st.container(border=True):
    st.markdown("**Revenue by product**")
    st.echarts_chart(
        build_product_chart(filtered),
        height=300,
        alt="Revenue by product line for the active dashboard filters",
    )

if ask_ai:
    ai_analyst_drawer(region, quarter)
```

</Collapse>

## Build the example

### Step 1: Share one cached query layer between dashboard and analyst

Define `load_sales_data()` with `@st.cache_data(ttl="15m")` and a shared `get_filtered_sales(region, quarter)` helper. Both the dashboard KPIs and the analyst's `run_analyst_tools(...)` call `get_filtered_sales(region, quarter)` — guaranteeing identical numbers and zero duplicate database queries.

### Step 2: Open the analyst in a right-hand side drawer

Decorate `ai_analyst_drawer(region, quarter)` with `@st.dialog("AI analyst", position="right", width="large")`:

- Passing the active `region` and `quarter` directly into the drawer pre-seeds the analyst with the dashboard's current filters.
- Because `st.chat_input` renders inline inside `@st.dialog` (rather than auto-pinning to the bottom of the main body), create a scrollable `messages_container = st.container(height=420)` above `st.chat_input(...)` and write both history and new turns inside `with messages_container:`.
- Because `@st.dialog` behaves like an `@st.fragment`, sending messages in `st.chat_input` inside the drawer reruns only the drawer and keeps the underlying dashboard intact.
- If you prefer an always-visible side panel instead of a modal drawer, store an `st.session_state.show_analyst` toggle and split the page into `main_col, analyst_col = st.columns([2, 1])` when toggled on.

### Step 3: Render tool steps and inline ECharts charts from message history

Store each message with a stable `uuid.uuid4().hex` ID, its `steps` list, and any `chart` option dict (never the rendered Streamlit element). When replaying history:

- Render `st.status(..., type="step", state="complete")` inside `st.status(..., type="compact", state="complete")` so reasoning stays neatly collapsed.
- Key each inline `st.echarts_chart` with `key=f"analyst_chart_{msg['id']}"` and pass `alt=msg["chart_alt"]` so charts don't replay their entry animation when new messages arrive.

### Step 4: Connect a real LLM with tool calling

Replace `run_analyst_tools` and `stream_text` with your LLM provider's tool-calling loop (OpenAI, Anthropic, or Snowflake Cortex), passing `get_filtered_sales` and `build_product_chart` as callable tools and including the active `region` and `quarter` in the system prompt:

```python
# Example system prompt snippet for a tool-calling LLM
system_prompt = (
    f"You are a revenue analyst. The user is viewing Region={region}, Quarter={quarter}. "
    "Always call get_filtered_sales(region, quarter) before quoting numbers."
)
```

Store API keys in `.streamlit/secrets.toml` and read them through [`st.secrets`](/develop/api-reference/connections/st.secrets).

### Step 5: Run the app

```bash
streamlit run app.py
```

Filter the dashboard to `EMEA`, click **Ask AI analyst**, and type `Show me a product breakdown chart` to watch the tool-call steps, streamed summary, and inline ECharts chart render in the side drawer.
