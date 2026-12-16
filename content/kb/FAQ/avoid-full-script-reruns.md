---
title: Does Streamlit rerun the whole script on every slider or filter change?
slug: /knowledge-base/using-streamlit/avoid-full-script-reruns
description: Learn how to prevent unnecessary full-script reruns in Streamlit using on_change="ignore", st.form, @st.fragment, and targeted st.rerun("key").
keywords: rerun, full script rerun, slider rerun, on_change ignore, st.form, st.fragment, targeted rerun, st.rerun, performance, partial rerun
---

# Does Streamlit rerun the whole script on every slider or filter change?

**No — you control when and what reruns.** While Streamlit reruns your script by default when a widget changes, four built-in mechanisms let you defer reruns completely or scope them to a single section of the page:

1. **`on_change="ignore"` (browser-buffered widgets):** Available on stateful input widgets such as `st.slider`, `st.selectbox`, `st.text_input`, and `st.number_input`. Users can adjust multiple filters or sliders in the browser with **zero Python reruns**; your script receives all buffered values on the next rerun (for example, when clicking an **Apply** or **Run** button).
2. **[`st.form`](/develop/api-reference/execution-flow/st.form):** Groups related inputs together and triggers one rerun only when the user clicks `st.form_submit_button`.
3. **[`@st.fragment`](/develop/api-reference/execution-flow/st.fragment):** Isolates an independent section of your page. Interacting with widgets inside the fragment reruns only that function, leaving the rest of the script untouched.
4. **Targeted fragment reruns (`st.rerun("key")`):** Give a fragment a stable name with `@st.fragment(key="results")` and call `st.rerun("results")` inside an outside widget's `on_click` or `on_change` callback to rerun only that named fragment.

```python
import streamlit as st

# 1. Buffer slider edits in the browser (zero reruns while dragging)
st.slider("Budget ($)", 10_000, 100_000, 50_000, step=5_000, key="budget", on_change="ignore")
st.slider("Target ROAS", 1.0, 5.0, 2.5, step=0.1, key="target_roas", on_change="ignore")


# 2. Isolate results in a keyed fragment and read the latest values from Session State
@st.fragment(key="results")
def results_panel() -> None:
    projected = st.session_state.budget * st.session_state.target_roas
    st.metric("Projected revenue", f"${projected:,.0f}", border=True)


# 3. Trigger only the "results" fragment from a button callback
st.button("Calculate", type="primary", on_click=lambda: st.rerun("results"))
results_panel()
```

For a full walkthrough combining buffered sliders, independent scenario fragments, `st.skeleton`, and caching, see [Handle slow calculations in interactive apps](/develop/tutorials/execution-flow/slow-calculations-and-buffered-inputs) and [Optimizing app performance](/develop/concepts/design/performance).
