---
title: Accessibility and WCAG 2.2
slug: /develop/concepts/design/accessibility
description: Learn how Streamlit approaches WCAG 2.2 Level A and AA accessibility, what the framework provides by default, what app authors must supply, and where to inspect the living command and theme audits.
keywords: accessibility, a11y, WCAG, WCAG 2.2, Section 508, EN 301 549, alt text, screen reader, keyboard navigation, contrast, landmarks, skip link
---

# Accessibility and WCAG 2.2

Streamlit targets **WCAG 2.2 Level A and AA** across its commands, app shell, and default themes — the criteria commonly referenced by US Section 508 and EN 301 549.

Accessibility conformance is a shared responsibility and applies to the **app you ship**, not to the library on its own. Streamlit maintains the detailed per-command and theme status directly in the `streamlit/streamlit` repository so it stays up to date with every release:

- **[Command WCAG 2.2 inventory (`wiki/accessibility-wcag.md`)](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-wcag.md):** Per-command status for charts, media, embeds, tables, and dataframes, including known library gaps.
- **[Theme and shell chrome inventory (`wiki/accessibility-theme.md`)](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-theme.md):** Default light/dark contrast floors, target-size measurements, and app-shell audits.

## Built-in defaults

Out of the box, Streamlit's app shell and native commands provide:

- **Landmarks and bypass blocks:** Semantic page landmarks and a "**Skip to main content**" link for keyboard users.
- **Keyboard operation and focus management:** Keyboard support across native widgets, visible focus indicators, and focus containment inside open [`st.dialog`](/develop/api-reference/execution-flow/st.dialog) modals and side drawers.
- **Accessible theme defaults and reduced motion:** Default light and dark themes designed around WCAG AA text contrast, plus `prefers-reduced-motion` support across animations.

Prefer native `st.*` commands over custom HTML or brittle CSS overrides — rebuilding navigation, headers, or inputs in raw HTML often drops keyboard and screen-reader support.

## Author checklist

An app's accessibility depends on author-supplied names, labels, and content:

1. **Add keyword-only `alt=` to visual and data displays.** Pass a concise, plain-text takeaway or purpose (not `"Line chart"` or `"Image of..."`) on charts, maps, images, media, embeds, tables, dataframes, and data editors. On `st.echarts_chart`, `alt=` replaces ECharts' generated description, so keep it specific (and update it when filters change). Decorative `alt=""` is only for `st.image` and `st.pyplot`; omit `alt=` on `st.logo`.
2. **Give every input a real label.** Never pass `label=""` on input widgets — use `label_visibility="collapsed"` or `"hidden"` when surrounding UI already names the control, and don't rely on `help=` or `placeholder=` as a substitute. For icon-only buttons, pass `""` with a descriptive Material icon (`icon=":material/delete:"`); name `st.chat_input` through its `placeholder`.
3. **Set descriptive page titles.** Call `st.set_page_config(page_title=...)`, or set per-page `st.Page(..., title=...)` titles in multipage apps.
4. **Don't rely on color alone.** Pair color with text, labels, or patterns, and pair dense visual charts with a concise `st.table` summary when screen-reader users need exact figures.
5. **Provide captions, transcripts, on-page errors, and theme contrast.** Pass `subtitles=` to `st.video` for non-YouTube speech videos, place transcripts near essential `st.audio`, use on-page alerts like [`st.error`](/develop/api-reference/status/st.error) for critical failures rather than [`st.toast`](/develop/api-reference/status/st.toast) alone, and re-check contrast when customizing `.streamlit/config.toml` colors.

```python
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Quarterly revenue dashboard")

revenue = pd.DataFrame(
    {
        "quarter": ["Q1", "Q2", "Q3", "Q4"],
        "revenue": [920_000, 1_050_000, 1_180_000, 1_310_000],
        "status": ["On target", "On target", "Above target", "Above target"],
    }
)

query = st.text_input(
    "Filter quarters",
    placeholder="Filter by quarter or status",
    label_visibility="collapsed",
)
filtered = (
    revenue[
        revenue["quarter"].str.contains(query, case=False, regex=False)
        | revenue["status"].str.contains(query, case=False, regex=False)
    ]
    if query
    else revenue
)

if filtered.empty:
    st.info("No quarters match your filter.")
else:
    if len(filtered) == 1:
        row = filtered.iloc[0]
        chart_alt = (
            f"{row['quarter']} revenue is ${row['revenue'] / 1_000_000:.2f}M ({row['status']})"
        )
    else:
        quarters = ", ".join(filtered["quarter"])
        chart_alt = (
            f"Revenue across {quarters}, ranging from "
            f"${filtered['revenue'].min() / 1_000_000:.2f}M to "
            f"${filtered['revenue'].max() / 1_000_000:.2f}M"
        )

    st.echarts_chart(
        {
            "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
            "dataset": {"source": filtered[["quarter", "revenue"]]},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value"},
            "series": [{"type": "bar", "encode": {"x": "quarter", "y": "revenue"}}],
        },
        alt=chart_alt,
    )

    with st.expander("View accessible data summary"):
        st.table(
            filtered,
            alt="Filtered quarterly revenue figures and target status",
        )
```
