---
title: st.plotly_chart
slug: /develop/api-reference/charts/st.plotly_chart
description: st.plotly_chart displays an interactive Plotly chart.
keywords: plotly_chart, plotly, chart, visualization, data, plot, graph, interactive, dashboard, web-based
---

<Autofunction function="streamlit.plotly_chart" />

## Chart selections

<Autofunction function="PlotlyState" />

<Autofunction function="PlotlySelectionState" />

## Preserve zoom and camera state across reruns

When a rerun updates a Plotly figure, Plotly resets the user's current zoom level, pan position, legend toggles, and 3D camera angle by default. To preserve those client-side view states across reruns, set a constant `uirevision` value in the figure's layout and give `st.plotly_chart` a stable `key`:

```python
fig.update_layout(uirevision="constant")
st.plotly_chart(fig, key="my_plotly_chart")
```

Whenever you want to intentionally reset the view (for example, when switching to a different dataset), change the `uirevision` value (such as passing the selected dataset name).

## Theming

Plotly charts are displayed using the Streamlit theme by default. This theme is sleek, user-friendly, and incorporates Streamlit's color palette. The added benefit is that your charts better integrate with the rest of your app's design.

The Streamlit theme is available from Streamlit 1.16.0 through the `theme="streamlit"` keyword argument. To disable it, and use Plotly's native theme, use `theme=None` instead.

Let's look at an example of charts with the Streamlit theme and the native Plotly theme:

```python
import plotly.express as px
import streamlit as st

df = px.data.gapminder()

fig = px.scatter(
    df.query("year==2007"),
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="continent",
    hover_name="country",
    log_x=True,
    size_max=60,
)

tab1, tab2 = st.tabs(["Streamlit theme (default)", "Plotly native theme"])
with tab1:
    # Use the Streamlit theme.
    # This is the default. So you can also omit the theme argument.
    st.plotly_chart(fig, theme="streamlit", width="stretch")
with tab2:
    # Use the native Plotly theme.
    st.plotly_chart(fig, theme=None, width="stretch")
```

Click the tabs in the interactive app below to see the charts with the Streamlit theme enabled and disabled.

<Cloud name="doc-plotly-chart-theme" height="525px" />

If you're wondering if your own customizations will still be taken into account, don't worry! You can still make changes to your chart configurations. In other words, although we now enable the Streamlit theme by default, you can overwrite it with custom colors or fonts. For example, if you want a chart line to be green instead of the default red, you can do it!

Here's an example of an Plotly chart where a custom color scale is defined and reflected:

```python
import plotly.express as px
import streamlit as st

st.subheader("Define a custom colorscale")
df = px.data.iris()
fig = px.scatter(
    df,
    x="sepal_width",
    y="sepal_length",
    color="sepal_length",
    color_continuous_scale="reds",
)

tab1, tab2 = st.tabs(["Streamlit theme (default)", "Plotly native theme"])
with tab1:
    st.plotly_chart(fig, theme="streamlit", width="stretch")
with tab2:
    st.plotly_chart(fig, theme=None, width="stretch")
```

Notice how the custom color scale is still reflected in the chart, even when the Streamlit theme is enabled 👇

<Cloud name="doc-plotly-custom-colors" height="650px" />

For many more examples of Plotly charts with and without the Streamlit theme, check out the [plotly.streamlit.app](https://plotly.streamlit.app).

<GitHubIssuesHint label="feature:st.plotly_chart" name="st.plotly_chart" />
