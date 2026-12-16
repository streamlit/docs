---
title: Working with Streamlit's execution model
slug: /develop/concepts/architecture
description: Explore comprehensive guides about Streamlit's architecture and execution model, including app lifecycle, caching, session state, forms, fragments, and widget behavior.
keywords: streamlit architecture, execution model, app lifecycle, streamlit reruns, session state, caching, forms, fragments, widget behavior, client-server model
---

# Working with Streamlit's execution model

<TileContainer layout="list">

<RefCard href="/develop/concepts/architecture/run-your-app">

<h5>Run your app</h5>

Understand how to start your Streamlit app.

</RefCard>

<RefCard href="/develop/concepts/architecture/architecture">

<h5>Streamlit's architecture</h5>

Understand Streamlit's client-server architecture and related considerations.

</RefCard>

<RefCard href="/develop/concepts/architecture/app-chrome">

<h5>The app chrome</h5>

Every Streamlit app has a few widgets in the top right to help you as you develop your app and help your users as they view your app. This is called the app chrome.

</RefCard>

<RefCard href="/develop/concepts/architecture/caching">

<h5>Caching</h5>

Make your app performant by caching results to avoid unnecessary recomputation with each rerun.

</RefCard>

<RefCard href="/develop/concepts/architecture/session-state">

<h5>Session State</h5>

Manage your app's statefulness with Session State.

</RefCard>

<RefCard href="/develop/concepts/architecture/forms">

<h5>Forms</h5>

Use forms to isolate user input and prevent unnecessary app reruns.

</RefCard>

<RefCard href="/develop/concepts/architecture/fragments">

<h5>Fragments</h5>

Restrict the scope of reruns to defined blocks of code with fragments.

</RefCard>

<RefCard href="/develop/concepts/architecture/controlling-reruns">

<h5>Controlling reruns</h5>

See how Streamlit optimizes reruns automatically and how to scope, batch, or skip reruns with caching, fragments, callbacks, and forms.

</RefCard>

<RefCard href="/develop/concepts/architecture/widget-behavior">

<h5>Widget behavior</h5>

Understand how widgets work in detail.

</RefCard>

<RefCard href="/develop/concepts/architecture/asgi-and-fastapi">

<h5>ASGI and FastAPI integration</h5>

Mount Streamlit inside an existing FastAPI or Starlette app, add custom routes and middleware, and run with Uvicorn via st.App.

</RefCard>

</TileContainer>
