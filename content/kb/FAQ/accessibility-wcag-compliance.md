---
title: Is Streamlit WCAG 2.2 AA accessible?
slug: /knowledge-base/using-streamlit/accessibility-wcag-compliance
description: Understand Streamlit's WCAG 2.2 Level A and AA accessibility support, built-in defaults, author responsibilities, and living per-command and theme WCAG audits.
keywords: WCAG, WCAG 2.2, AA accessible, accessibility, Section 508, EN 301 549, alt text, screen reader, contrast, keyboard navigation
---

# Is Streamlit WCAG 2.2 AA accessible?

Streamlit targets **WCAG 2.2 Level A and AA** across its commands and default themes (the criteria commonly referenced by US Section 508 and EN 301 549; see the [command WCAG 2.2 inventory](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-wcag.md)), while conformance itself applies to the **complete app you ship** rather than the library alone.

## What Streamlit provides by default

- **Landmarks and bypass blocks:** A `<main>` landmark, a named page-navigation (`<nav>`) landmark for multipage apps, and a "**Skip to main content**" link.
- **Default AA contrast:** Built-in light and dark themes target WCAG AA text contrast for body text, muted/secondary UI text, links, and white labels on primary buttons when you keep the default colors (see exact contrast floors in [`wiki/accessibility-theme.md`](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-theme.md)).
- **Keyboard support and reduced motion:** Most native widgets — including `st.date_input`, `st.time_input`, `st.multiselect`, top navigation, and focus-trapped `st.dialog` modals/drawers — are keyboard-operable, and animations respect `prefers-reduced-motion`.

## What app authors must supply

To build an accessible app with Streamlit:

- Pass keyword-only `alt=` with a concise takeaway or purpose on charts, maps, tables, dataframes, data editors, images, audio, video, iframes, and PDFs (do not pass `alt=` to `st.logo`).
- Give every input widget a real label (use `label_visibility="collapsed"` if hiding it visually, never `label=""`).
- Set descriptive browser titles with `st.set_page_config(page_title=...)` or per-page `st.Page` titles.
- Avoid color-only encodings, supply `subtitles=` for non-YouTube speech videos, and use on-page alerts like `st.error` rather than `st.toast` alone for critical errors.

```python
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Monthly uptime report")
df = pd.DataFrame({"month": ["Jan", "Feb", "Mar"], "uptime_pct": [99.91, 99.95, 99.98]})
st.line_chart(df, x="month", y="uptime_pct", alt="Monthly uptime improving from 99.91% to 99.98%")
```

## Where to check per-command status and known gaps

For the author checklist, read [Accessibility and WCAG 2.2](/develop/concepts/design/accessibility). For the living per-command and theme scorecards — including documented library gaps — inspect [`wiki/accessibility-wcag.md`](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-wcag.md) and [`wiki/accessibility-theme.md`](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-theme.md) in the `streamlit/streamlit` repository.
