---
title: st.card
slug: /develop/api-reference/layout/st.card
description: st.card displays a titled panel container with a header and a body that can hold any elements.
keywords: st.card, card, panel, dashboard, titled container, header, header_extras, elevated, surface, layout
---

<Autofunction function="streamlit.card" />

<Autofunction function="CardContainer.header_extras" />

The `header_extras` slot is content-width and sits on the right side of the header. Button-like widgets there use `size="small"` unless you set `size`. Use `label_visibility="collapsed"` for labeled widgets so they stay compact. In the following example, `header_extras` holds a status badge and a segmented control that changes the chart:

```python
import streamlit as st
from numpy.random import default_rng as rng

df = rng(0).standard_normal((30, 1))

with st.card("Signups", caption="Per day") as card:
    extras = card.header_extras
    extras.badge("Live", color="green")
    period = extras.segmented_control(
        "Period",
        ["7 days", "30 days"],
        default="30 days",
        label_visibility="collapsed",
    )
    st.line_chart(df[:7] if period == "7 days" else df)
```

<Cloud name="doc-card-header-extras" height="420px" />

<GitHubIssuesHint label="feature:st.card" name="st.card" />
