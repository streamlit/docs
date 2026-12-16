---
title: Use core features to work with Streamlit's execution model
slug: /develop/tutorials/execution-flow
description: Master Streamlit's execution model with tutorials on fragments, reruns, and execution control for optimal app performance and user experience.
keywords: execution flow, fragments, reruns, execution model, st.fragment, performance optimization, execution control, rerun behavior
---

# Use core features to work with Streamlit's execution model

<TileContainer layout="list">

<RefCard href="/develop/tutorials/execution-flow/slow-calculations-and-buffered-inputs">

<h5>Handle slow calculations in interactive apps</h5>

Keep slow simulations responsive with `on_change="ignore"`, independent fragments, targeted reruns, `st.skeleton`, `st.status`, and `async`/`await`.

</RefCard>

<RefCard href="/develop/tutorials/execution-flow/stream-logs-with-socketio">

<h5>Stream real-time logs with Socket.IO</h5>

Mount a `python-socketio` ASGI server inside `st.App` to stream live backend logs and send bidirectional commands back to workers.

</RefCard>

</TileContainer>

## Fragments

<TileContainer layout="list">

<RefCard href="/develop/tutorials/execution-flow/trigger-a-full-script-rerun-from-a-fragment">

<h5>Trigger a full-script rerun from inside a fragment</h5>

Call `st.rerun` from inside a fragment to trigger a full-script rerun when a condition is met.

</RefCard>

<RefCard href="/develop/tutorials/execution-flow/create-a-multiple-container-fragment">

<h5>Create a fragment across multiple containers</h5>

Use a fragment to write to multiple containers across your app.

</RefCard>

<RefCard href="/develop/tutorials/execution-flow/start-and-stop-fragment-auto-reruns">

<h5>Start and stop a streaming fragment</h5>

Use a fragment to live-stream data. Use a button to start and stop the live-streaming.

</RefCard>

<RefCard href="/develop/tutorials/execution-flow/run-fragments-in-parallel">

<h5>Speed up your app with parallel fragments</h5>

Set up fragments with long load times to run concurrently.

</RefCard>

</TileContainer>
