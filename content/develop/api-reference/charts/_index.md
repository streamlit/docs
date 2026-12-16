---
title: Chart elements
slug: /develop/api-reference/charts
description: Create interactive data visualizations with Streamlit's native chart elements, including Apache ECharts, simple charts, Altair, Vega-Lite, Plotly, PyDeck, Mermaid, Graphviz, and Matplotlib.
keywords: charts, visualization, echarts, matplotlib, vega-lite, dashboards, cross-filtering, deck.gl, altair, plotly, bokeh, pydeck, graphviz, maps, line chart, bar chart, area chart, scatter chart
---

# Chart elements

Streamlit's native charts cover nearly every visual a data app or dashboard
needs. [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart)
([Apache ECharts](https://echarts.apache.org/)) is the recommended command for
new charts and dashboards, from simple line and bar charts to sankey diagrams,
gauges, and network graphs. For a quick one-line chart from a dataframe without
customization, use the simple chart commands like `st.line_chart` and
`st.bar_chart`. Streamlit also supports
[Vega-Lite](https://vega.github.io/vega-lite/) through Altair, Plotly,
Matplotlib, [deck.gl](https://github.com/uber/deck.gl) maps, and Mermaid and
Graphviz diagrams. Plotly and Matplotlib are optional packages; install them
with `pip install "streamlit[charts]"`.

<Tip>

Not sure which command to use? See [Choosing and using charts](/develop/concepts/design/charts). Rebuilding visuals from a Power BI or Tableau dashboard? See [Coming from a BI tool?](/develop/concepts/design/dashboards#coming-from-a-bi-tool) for a mapping of BI visuals, filters, and drill-downs to Streamlit.

</Tip>

## Simple chart elements

<TileContainer>
<RefCard href="/develop/api-reference/charts/st.area_chart">
<Image pure alt="screenshot" src="/images/api/area_chart.jpg" />

<h4>Simple area charts</h4>

Display an area chart.

```python
st.area_chart(my_data_frame)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.bar_chart">
<Image pure alt="screenshot" src="/images/api/bar_chart.jpg" />

<h4>Simple bar charts</h4>

Display a bar chart.

```python
st.bar_chart(my_data_frame)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.line_chart">
<Image pure alt="screenshot" src="/images/api/line_chart.jpg" />

<h4>Simple line charts</h4>

Display a line chart.

```python
st.line_chart(my_data_frame)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.scatter_chart">
<Image pure alt="screenshot" src="/images/api/scatter_chart.svg" />

<h4>Simple scatter charts</h4>

Display a scatter chart.

```python
st.scatter_chart(my_data_frame)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.map">
<Image pure alt="screenshot" src="/images/api/map.jpg" />

<h4>Scatterplots on maps</h4>

Display a map with points on it.

```python
st.map(my_data_frame)
```

</RefCard>
</TileContainer>

## Advanced chart elements

<TileContainer>
<RefCard href="/develop/api-reference/charts/st.echarts_chart">

<Image pure alt="screenshot" src="/images/api/echarts_chart.jpg" />

<h4>ECharts</h4>

Display an interactive Apache ECharts chart—the recommended command for dashboards and most charts.

```python
st.echarts_chart(my_echarts_option)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.altair_chart">
<Image pure alt="screenshot" src="/images/api/vega_lite_chart.jpg" />

<h4>Altair</h4>

Display a chart using the Altair library.

```python
st.altair_chart(my_altair_chart)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.vega_lite_chart">
<Image pure alt="screenshot" src="/images/api/vega_lite_chart.jpg" />

<h4>Vega-Lite</h4>

Display a chart using the Vega-Lite library.

```python
st.vega_lite_chart(my_vega_lite_chart)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.plotly_chart">
<Image pure alt="screenshot" src="/images/api/plotly_chart.jpg" />

<h4>Plotly</h4>

Display an interactive Plotly chart.

```python
st.plotly_chart(my_plotly_chart)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.pydeck_chart">
<Image pure alt="screenshot" src="/images/api/pydeck_chart.jpg" />

<h4>PyDeck</h4>

Display a chart using the PyDeck library.

```python
st.pydeck_chart(my_pydeck_chart)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.mermaid_chart">

<Image pure alt="screenshot" src="/images/api/mermaid_chart.jpg" />

<h4>Mermaid chart</h4>

Display a Mermaid diagram.

```python
st.mermaid_chart("graph LR\n  A --> B")
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.graphviz_chart">
<Image pure alt="screenshot" src="/images/api/graphviz_chart.jpg" />

<h4>GraphViz</h4>

Display a graph using the dagre-d3 library.

```python
st.graphviz_chart(my_graphviz_spec)
```

</RefCard>
<RefCard href="/develop/api-reference/charts/st.pyplot">
<Image pure alt="screenshot" src="/images/api/pyplot.jpg" />

<h4>Matplotlib</h4>

Display a matplotlib.pyplot figure.

```python
st.pyplot(my_mpl_figure)
```

</RefCard>
</TileContainer>
