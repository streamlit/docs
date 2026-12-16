---
title: App model summary
slug: /get-started/fundamentals/summary
description: A summary of Streamlit's app model including execution flow, data handling, and state management.
keywords: app model, execution flow, data handling, state management, streamlit architecture, app summary, fundamentals recap
---

# App model summary

Now that you know a little more about all the individual pieces, let's close
the loop and review how it works together:

1. Streamlit apps are Python scripts that run from top to bottom.
1. Every time a user opens a browser tab pointing to your app, the script is executed and a new session starts.
1. As the script executes, Streamlit draws its output live in a browser.
1. By default, when a user interacts with a widget, your script is re-executed and Streamlit incrementally updates the changed output in the browser.
   - The output value of that widget matches the new value during that rerun.
   - You can scope or defer reruns with [fragments](/develop/concepts/architecture/fragments), keyed fragment reruns (`st.rerun("key")`), `on_change="ignore"`, and [forms](/develop/concepts/architecture/forms). See [Controlling reruns](/develop/concepts/architecture/controlling-reruns).
1. Scripts use the Streamlit cache to avoid recomputing expensive functions, so updates happen very fast.
1. Session State lets you save information that persists between reruns when you need more than a simple widget.
1. Streamlit apps can contain multiple pages. Define each page with `st.Page`, and connect them with `st.navigation` in your entrypoint file.

![The Streamlit app model](/images/app_model.png)
