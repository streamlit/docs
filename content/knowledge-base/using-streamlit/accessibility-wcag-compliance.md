---
title: Is Streamlit WCAG 2.2 AA accessible?
slug: /knowledge-base/using-streamlit/accessibility-wcag-compliance
description: Understand Streamlit's WCAG 2.2 Level A and AA accessibility approach, author responsibilities, and living per-command and theme WCAG audits.
keywords: WCAG, WCAG 2.2, AA accessible, accessibility, Section 508, EN 301 549, alt text, screen reader, contrast, keyboard navigation
---

# Is Streamlit WCAG 2.2 AA accessible?

Streamlit targets **WCAG 2.2 Level A and AA** across its commands, app shell, and default themes (the criteria commonly referenced by US Section 508 and EN 301 549). Conformance applies to the **complete app you ship** rather than the library alone: Streamlit provides accessible primitives, landmarks, keyboard support, and default theme contrast, while your app supplies `alt=` text, real widget labels, descriptive page titles, captions/transcripts, and non-color cues.

```python
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Monthly uptime report")
df = pd.DataFrame({"month": ["Jan", "Feb", "Mar"], "uptime_pct": [99.91, 99.95, 99.98]})
st.line_chart(df, x="month", y="uptime_pct", alt="Monthly uptime improving from 99.91% to 99.98%")
```

## Further reading and living audits

- **[Accessibility and WCAG 2.2](/develop/concepts/design/accessibility):** Author checklist and runnable example.
- **[Command WCAG 2.2 inventory (`wiki/accessibility-wcag.md`)](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-wcag.md):** Living per-command status and known library gaps.
- **[Theme and shell chrome inventory (`wiki/accessibility-theme.md`)](https://github.com/streamlit/streamlit/blob/develop/wiki/accessibility-theme.md):** Living contrast floors, target sizes, and app-shell scorecards.
