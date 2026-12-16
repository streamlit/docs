---
title: st.rerun
slug: /develop/api-reference/execution-flow/st.rerun
description: st.rerun stops the current script run and immediately reruns the script, the current fragment, or named fragments.
keywords: st.rerun, rerun, script, execution, control flow, experimental_rerun, refresh, restart, fragment key, keyed rerun, event-scoped rerun, fragment rerun
---

<Autofunction function="streamlit.rerun" oldName="streamlit.experimental_rerun" />

### Caveats for `st.rerun`

`st.rerun` is a useful tool to control execution flow, especially when targeting a named fragment (`st.rerun("<key>")`) from a callback. When triggering full-script reruns (`st.rerun()`), keep a few caveats in mind:

- Additional script runs may be inefficient and slower.
- Excessive reruns may complicate your app's logic and be harder to follow.
- If misused, infinite looping may crash your app.

In many cases where `st.rerun` works, [callbacks](/develop/api-reference/caching-and-state/st.session_state#use-callbacks-to-update-session-state) may be a cleaner alternative. [Containers](/develop/api-reference/layout) may also be helpful.

### Keyed fragment reruns from callbacks

Inside a widget callback (`on_change`, `on_click`), you can call `st.rerun("<key>")` with a [fragment key](/develop/concepts/architecture/fragments#target-a-fragment-from-outside-with-a-key) to rerun only the named fragment instead of the full app. See [Working with fragments](/develop/concepts/architecture/fragments#target-a-fragment-from-outside-with-a-key) for details and examples.

### A simple example in three variations

###### Using `st.rerun` to update an earlier header

```python
import streamlit as st

if "value" not in st.session_state:
    st.session_state.value = "Title"

##### Option using st.rerun #####
st.header(st.session_state.value)

if st.button("Foo"):
    st.session_state.value = "Foo"
    st.rerun()
```

###### Using a callback to update an earlier header

```python
##### Option using a callback #####
st.header(st.session_state.value)

def update_value():
    st.session_state.value = "Bar"

st.button("Bar", on_click=update_value)
```

###### Using containers to update an earlier header

```python
##### Option using a container #####
container = st.container()

if st.button("Baz"):
    st.session_state.value = "Baz"

container.header(st.session_state.value)
```

<GitHubIssuesHint label="feature:st.rerun" name="st.rerun" />
