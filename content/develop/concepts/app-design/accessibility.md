---
title: Accessibility and WCAG 2.2
slug: /develop/concepts/design/accessibility
description: Learn how Streamlit supports WCAG 2.2 Level A and AA accessibility, what the framework provides by default, what app authors must supply, and where to inspect the living command and theme audits.
keywords: accessibility, a11y, WCAG, WCAG 2.2, Section 508, EN 301 549, alt text, screen reader, keyboard navigation, contrast, landmarks, skip link
---

# Accessibility and WCAG 2.2

Streamlit targets **WCAG 2.2 Level A and AA** across its commands, app shell, and default themes — the criteria commonly referenced by US Section 508 and EN 301 549. See the [command WCAG 2.2 inventory](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-wcag.md) for current per-command status.

Accessibility conformance is a shared responsibility and applies to the **app you ship**, not to the library on its own. Streamlit provides accessible primitives and theme defaults, while your app supplies meaningful text alternatives, clear labels, captions, and non-color encodings for your content.

## Built-in accessibility defaults

Out of the box, Streamlit's app shell and native commands provide:

- **Landmarks and bypass blocks:** A `<main>` landmark, a named page-navigation (`<nav>`) landmark when multipage navigation is shown, and a "**Skip to main content**" link for keyboard users.
- **Keyboard operation and focus management:** Most native widgets — including `st.date_input`, `st.time_input`, `st.multiselect`, and top navigation — are keyboard-operable, with visible focus indicators and focus containment inside open [`st.dialog`](/develop/api-reference/execution-flow/st.dialog) modals and side drawers.
- **Default AA text contrast:** Streamlit's default light and dark themes target WCAG AA text contrast for body text, secondary/muted UI text, links, and white labels on primary buttons when you keep the default colors (see exact contrast floors and measurements in [`wiki/accessibility-theme.md`](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-theme.md)).
- **Target sizing and reduced motion:** Key shell controls (such as main-menu triggers, sidebar expand/collapse controls, and element toolbar actions) target WCAG AA minimum target sizes as tracked in [`wiki/accessibility-theme.md`](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-theme.md), and animations across modals, tabs, skeletons, and shimmer indicators respect `prefers-reduced-motion`.

<Tip>

Prefer native `st.*` commands over custom HTML, raw CSS chrome, or third-party widgets. Rebuilding headers, navigation, or inputs in raw HTML often removes keyboard, focus, and screen-reader behavior that Streamlit already provides.

</Tip>

## Author checklist

Even with accessible defaults, an app still fails an audit if author-supplied content lacks names, labels, or non-color cues. Apply these essentials in every app:

1. **Add keyword-only `alt=` to visual and data displays.** Pass a concise, plain-text `alt=` describing the takeaway or purpose (not `"Line chart"` or `"Image of..."`) on `st.image`, `st.pyplot`, charts, maps, `st.video`, `st.audio`, `st.iframe`, `st.pdf`, `st.table`, `st.dataframe`, and `st.data_editor`. On `st.echarts_chart`, `alt=` replaces ECharts' generated description, so keep it specific. Decorative `alt=""` is only for `st.image` and `st.pyplot`. Do not pass `alt=` to app-chrome commands like `st.logo`.
2. **Give every input a real label.** Never pass `label=""` on input widgets, and don't rely on `help=` or `placeholder=` as a label substitute — use `label_visibility="collapsed"` or `"hidden"` when the surrounding UI already names the control. For icon-only buttons, pass `""` with a descriptive Material icon (`icon=":material/delete:"`). Name `st.chat_input` through its `placeholder`.
3. **Set descriptive page titles.** Call `st.set_page_config(page_title=...)` so browser tabs don't fall back to a filename like `streamlit_app`. In multipage apps, prefer descriptive per-page `st.Page(..., title=...)` titles instead of one global `page_title`.
4. **Don't rely on color alone.** Pair color with text, direct labels, or patterns in charts, metrics, and status indicators. For dense visual charts where screen-reader users need exact values, pair the chart with a concise, keyboard-accessible `st.table` summary (for example inside an expander).
5. **Provide captions, transcripts, and on-page errors.** Pass `subtitles=` to `st.video` for non-YouTube videos with speech (or use captioned videos on YouTube), place a transcript nearby for essential `st.audio`, and show critical errors with [`st.error`](/develop/api-reference/status/st.error) rather than [`st.toast`](/develop/api-reference/status/st.toast) alone.
6. **Check contrast when customizing themes.** Custom `.streamlit/config.toml` palettes and named Markdown colors can weaken default contrast; verify that body text, sidebar surfaces, and white primary-button labels maintain readable contrast.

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

## Living command and theme audits

Streamlit maintains per-command and theme WCAG 2.2 A/AA scorecards — including known library gaps and exact contrast measurements — directly in the `streamlit/streamlit` repository:

- **[Command WCAG 2.2 inventory (`wiki/accessibility-wcag.md`)](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-wcag.md):** Per-command matrix for charts, media, embeds, tables, dataframes, and data editors showing which criteria are met by the library, require author content, or have known library gaps.
- **[Theme and shell chrome inventory (`wiki/accessibility-theme.md`)](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-theme.md):** Default light/dark contrast floors, target-size measurements, and shared app-frame surface audits (header, sidebar, navigation, overlays, toolbars, and toasts).

If you hit a known library gap listed in those inventories, use native alternatives (such as `st.error` instead of `st.toast` for critical messages, or `st.table` for compact accessible summaries) rather than brittle CSS overrides.
