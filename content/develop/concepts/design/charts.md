---
title: Choosing and using charts
slug: /develop/concepts/design/charts
description: Learn which Streamlit chart command to use for each kind of visualization, how to keep charts consistent across a page, how to use Apache ECharts well, how to read chart selections, and how to chart large datasets.
keywords: charts, choose a chart, chart selection, st.echarts_chart, st.line_chart, st.bar_chart, st.altair_chart, st.plotly_chart, st.pyplot, st.map, st.pydeck_chart, st.mermaid_chart, st.graphviz_chart, echarts, apache echarts, vega-lite, large datasets, accessible charts, alt text
---

# Choosing and using charts

Streamlit has native commands for several charting libraries. They differ in which chart types they support, how interactive they are, how well they match your app's theme, and how they handle large data. This guide helps you pick a chart command and use it well.

## Summary

1. Default to `st.echarts_chart` for new charts and dashboards, including simple line, bar, area, and scatter charts.
2. Use the built-in simple charts (`st.line_chart`, `st.bar_chart`, `st.area_chart`, `st.scatter_chart`) as a one-line shortcut for a quick look at a dataframe on pages without ECharts charts. Move to `st.echarts_chart` when you need more control.
3. Use `st.altair_chart` for Vega-Lite features that ECharts lacks (faceting, statistical transforms, linked brushing), `st.plotly_chart` for 3D and scientific charts, and `st.pyplot` only for Matplotlib figures you already have.
4. Prefer one charting library per page, and set chart colors in your theme instead of per chart.
5. Pass `alt` to every chart so assistive technologies can describe it.
6. Aggregate large data before you chart it, and pass dataframes to `st.echarts_chart` through `dataset.source`.

## Choose a chart command

Default to [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart) (available since Streamlit 1.64.0) for new charts. It follows your app's theme (including light and dark mode), covers the widest range of chart types, animates when the data changes, supports a built-in zoom slider (`dataZoom`), sends dataframes to the browser efficiently as Arrow when passed in `dataset.source`, and stays fast with large datasets.

Rank chart commands in this order:

1. **`st.echarts_chart`:** The recommended choice for dashboards and most charts, including simple line, bar, area, and scatter charts.
2. **Built-in simple charts** (`st.line_chart`, `st.bar_chart`, `st.area_chart`, `st.scatter_chart`): A one-line shortcut for a quick look at a dataframe, such as while exploring data. They render with Vega, so on a page or app that already has ECharts charts, draw simple charts with `st.echarts_chart` too.
3. **`st.altair_chart` and `st.vega_lite_chart`:** Vega-Lite features that ECharts lacks, or an existing Altair chart or Vega-Lite specification.
4. **`st.plotly_chart`:** 3D and scientific charts, or an existing Plotly figure.
5. **Other chart commands** (`st.pyplot`, third-party chart components): Only for a figure you already have or a library that only produces that output.

| Need                                                                                                                                             | Use                                                                                                                                                                                                                                                                                                                                                                                                     |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Line, bar, area, scatter, pie, heatmap, or combined charts, simple ones included, and every chart on a dashboard                                 | [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart)                                                                                                                                                                                                                                                                                                                                    |
| Network graphs, trees, sankey, chord, sunburst, treemap, gauge, radar, funnel, calendar heatmap, or candlestick charts                           | `st.echarts_chart`                                                                                                                                                                                                                                                                                                                                                                                      |
| Chart titles, custom tooltips, dual axes, log scales, or annotations (`markLine`, `markArea`)                                                    | `st.echarts_chart`                                                                                                                                                                                                                                                                                                                                                                                      |
| Clicking a point, bar, network node, or sankey link to drive your app                                                                            | `st.echarts_chart` (see [Chart selections](#chart-selections))                                                                                                                                                                                                                                                                                                                                          |
| A built-in zoom slider (`dataZoom`), in-chart toolbox, or color-range filter (`visualMap`)                                                       | `st.echarts_chart`                                                                                                                                                                                                                                                                                                                                                                                      |
| Values that animate when a widget changes the data                                                                                               | `st.echarts_chart`                                                                                                                                                                                                                                                                                                                                                                                      |
| Line, bar, or scatter charts with more than about 100,000 points, or tens of thousands of points whose data changes often                        | `st.echarts_chart` (see [Chart large datasets](#chart-large-datasets))                                                                                                                                                                                                                                                                                                                                  |
| An existing ECharts option, JSON string, or `pyecharts` chart                                                                                    | `st.echarts_chart`                                                                                                                                                                                                                                                                                                                                                                                      |
| A quick look at a dataframe as a line, bar, area, or scatter chart, on a page without ECharts charts                                             | [`st.line_chart`](/develop/api-reference/charts/st.line_chart), [`st.bar_chart`](/develop/api-reference/charts/st.bar_chart), [`st.area_chart`](/develop/api-reference/charts/st.area_chart), [`st.scatter_chart`](/develop/api-reference/charts/st.scatter_chart)                                                                                                                                      |
| Faceting into small multiples, statistical transforms (regression, density, LOESS), or brushing one chart to filter linked views without a rerun | [`st.altair_chart`](/develop/api-reference/charts/st.altair_chart) (Altair is installed with Streamlit)                                                                                                                                                                                                                                                                                                 |
| An existing Altair chart or Vega-Lite JSON specification                                                                                         | `st.altair_chart` or [`st.vega_lite_chart`](/develop/api-reference/charts/st.vega_lite_chart)                                                                                                                                                                                                                                                                                                           |
| 3D surfaces, meshes, or volumes; violin, ternary, or carpet plots; or an existing Plotly figure                                                  | [`st.plotly_chart`](/develop/api-reference/charts/st.plotly_chart)                                                                                                                                                                                                                                                                                                                                      |
| An existing Matplotlib or seaborn figure                                                                                                         | [`st.pyplot`](/develop/api-reference/charts/st.pyplot) (static image; not for new charts)                                                                                                                                                                                                                                                                                                               |
| Points on a map                                                                                                                                  | [`st.map`](/develop/api-reference/charts/st.map)                                                                                                                                                                                                                                                                                                                                                        |
| Layered, 3D, or interactive geospatial data                                                                                                      | [`st.pydeck_chart`](/develop/api-reference/charts/st.pydeck_chart)                                                                                                                                                                                                                                                                                                                                      |
| Flowcharts, sequence diagrams, or entity-relationship diagrams                                                                                   | [`st.mermaid_chart`](/develop/api-reference/charts/st.mermaid_chart)                                                                                                                                                                                                                                                                                                                                    |
| A diagram that needs Graphviz layout engines or clusters                                                                                         | [`st.graphviz_chart`](/develop/api-reference/charts/st.graphviz_chart)                                                                                                                                                                                                                                                                                                                                  |
| A small trend inside a metric or table cell                                                                                                      | `chart_data` in [`st.metric`](/develop/api-reference/data/st.metric), or [`LineChartColumn`](/develop/api-reference/data/st.column_config/st.column_config.linechartcolumn), [`BarChartColumn`](/develop/api-reference/data/st.column_config/st.column_config.barchartcolumn), and [`AreaChartColumn`](/develop/api-reference/data/st.column_config/st.column_config.areachartcolumn) in `st.dataframe` |

When a built-in chart runs out of options, move it to `st.echarts_chart`. Use `st.altair_chart` only for the Vega-Lite-only features above.

## Keep charts consistent

Charting libraries differ in their tooltips, legends, toolbars, zoom behavior, and selection gestures. When you mix libraries on a page, the charts look and behave inconsistently. Prefer one charting library per page, and ideally across your whole app, and combine libraries only when a chart needs a type or feature the main library lacks.

- Default to `st.echarts_chart` for every chart on a page, simple ones included. When a page or app already has ECharts charts, draw simple charts with `st.echarts_chart` too. A built-in chart is fine as a quick view where no ECharts charts exist.
- A single Altair chart for a Vega-Lite-only feature, such as faceting, on an otherwise ECharts page is fine.
- The built-in charts and `st.altair_chart` are both Vega-based and share one look, so mixing those two is fine.
- In an existing app with Vega-based charts, a small change can stay in that engine. Move the page to `st.echarts_chart` when you rework its charts.
- Sparklines in `st.metric` and chart columns in `st.dataframe` fit next to either library.

Keep each chart's default `theme="streamlit"` so all charts use your app's fonts and colors. To change the chart palette, set [`chartCategoricalColors` and `chartSequentialColors`](/develop/api-reference/configuration/config.toml#theme) in your theme configuration instead of setting colors on each chart.

## Give charts accessible names

Pass the keyword-only `alt` parameter to every chart, map, and diagram. Screen readers announce it as the chart's name. Write a short, plain-text name that states the chart's takeaway or subject instead of naming the chart type or listing data. For broader accessibility defaults, see [Accessibility and WCAG 2.2](/develop/concepts/design/accessibility).

```python
st.bar_chart(
    df,
    x="category",
    y="revenue",
    alt="Revenue by product line, highest for Enterprise",
)
```

- Markdown isn't rendered in `alt`, so screen readers announce Markdown syntax literally.
- On `st.echarts_chart`, `alt` replaces the description that ECharts generates from your data, so a vague name is worse than none.
- Streamlit ignores an empty or whitespace-only `alt` (the same as omitting it) and logs a warning, except for `alt=""` on `st.image` and `st.pyplot`, which marks decorative elements.

## Apache ECharts

`st.echarts_chart` is available since Streamlit 1.64.0 (with `on_select` selections, Arrow `dataset.source` support, and number formatters added in 1.67.0–1.68.0) and ships with **Apache ECharts 6.1**. Prefer docs and examples for ECharts 6 over older tutorials written for ECharts 4 or 5.

`st.echarts_chart` accepts an [ECharts option](https://echarts.apache.org/en/option.html) as a dictionary, a JSON string, or a `pyecharts` chart. Build the chart from one dataframe (pandas, Polars, PyArrow, and others) in `dataset.source` rather than inline Python lists in `series.data` or `xAxis.data`. Always do this for more than about 1,000 rows, and don't call `.tolist()` or `.to_list()` on a column to fill `series.data`. Graph, sankey, chord, tree, treemap, sunburst, `themeRiver`, and `lines` (coordinate-pair lines, not `line`) series don't read `dataset`, so pass them plain Python values in `series.data` (and `series.links`).

Using a dataframe in `dataset.source` has several advantages:

- **Faster for large data.** Streamlit sends the dataframe as Arrow, which is smaller and faster than inline values and keeps its column order. Map columns with `series[i].encode` when column order isn't enough.
- **Missing values and whole columns.** In `dataset.source`, missing values become `null`, and a whole column (an array or Series) can be the source. In inline values (for example, `series.data` or `markLine`), scalars convert the same way—NumPy numbers and booleans, datetimes (ISO strings, UTC if timezone-aware), durations (milliseconds), and `Decimal`—while arrays, Series, and missing values (`NaN`, `pd.NaT`, `pd.NA`) raise an error.
- **Show data.** The chart's hover toolbar gets a **Show data** button that displays the dataframe as a table. With several dataframes, the button is hidden.
- **Agent API.** The [agent API](/develop/concepts/ai-agents/agent-access) reports the dataframe as a table (schema, preview, and full data). Inline values only appear inside the raw option, and charts with several dataframes report the option without a table.

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame(
    {
        "product": ["Matcha", "Milk tea", "Cocoa"],
        "2025": [43.3, 83.1, 86.4],
        "2026": [85.8, 73.4, 65.2],
    }
)

st.echarts_chart(
    {
        "legend": {},
        "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
        "dataset": {"source": df},
        "xAxis": {"type": "category"},
        "yAxis": {},
        "series": [{"type": "bar"}, {"type": "bar"}],
    },
    alt="Sales by product for 2025 and 2026, Matcha up the most",
)
```

Keep these points in mind:

- **Reset the index to plot it.** Streamlit doesn't send the dataframe index, so call `df.reset_index()` if you want to plot it.
- **Only `dataset.source` accepts a dataframe.** Passing a dataframe in `series.data` or `xAxis.data` raises an error.
- **JSON-compatible options only.** JavaScript callbacks (`formatter` functions, `JsCode`), `custom` series, GeoJSON map registration, and ECharts GL / 3D charts raise an error. If you need JavaScript callbacks or ECharts GL, use a [custom component](/develop/concepts/custom-components/components-v2) or a community component.
- **Format values without JavaScript.** Set `tooltip.valueFormatter` (or `series[i].tooltip.valueFormatter`) to an `st.metric` number format such as `"dollar"`, `"compact"`, or `"%,d visits"`. String templates like `"{b}: {c}"` work in labels and tooltips, and tooltip templates also expand `{@dimension}` and `{@[index]}`. One format applies to every value of a series, so set `encode.tooltip` to the dimensions the tooltip should show. With a dataframe source, the tooltip displays each `encode.tooltip` dimension on its own line, labeled with its column name.
- **Number formats in labels.** `axisLabel.formatter` and series `label.formatter` accept the same number formats. Use `"percent"` on 0–1 shares instead of rescaling them to 0–100. On a pie chart, `"percent"` formats the slice value, so use `"{d}%"` for slice shares.
- **Numbers on a category axis are positions.** A marker at `{"xAxis": 2023}` means category index 2023 (0-based), not the label `"2023"`, so a year axis drops it. Pass labels as strings, and cast numeric category columns such as years with `.astype(str)`.
- **Text in the option is plain text.** Markdown doesn't render in `title.text` or labels. Put formatted copy in `st.markdown` next to the chart.
- **Leave bar corners to the theme.** Unstacked bars without negative values get rounded outer corners that follow `theme.baseRadius`, so don't copy a fixed `itemStyle.borderRadius` from ECharts examples. For square bars, set `"borderRadius": 0`.
- **Annotate with mark components.** `markLine` draws a milestone at an x-axis value (on a category axis, the category label), and `markArea` shades a range such as forecast months. Add them to a data series: the theme draws a dashed line in a faded `textColor` and a faint neutral band in both light and dark mode. For a colored mark, set `itemStyle.color` on the `markLine` or `markArea` (a series' own color also carries over to its marks). Leave mark label `color` unset so text contrasts in light and dark mode, and place a `markArea` label at `"position": "top"`, because ECharts draws light text inside a translucent area. Use `itemStyle.decal` to hatch projected or estimated bars.
- **Updates animate.** When a rerun changes the data, values transition from the old to the new state, and `universalTransition` on a series morphs between chart types. Give an `on_select` chart a `key`; without one, each data change remounts it and replays the entry animation.
- **Size horizontal bars by category count.** `height="content"` is a fixed 350 pixels, which squeezes many bars and hides labels. Use roughly `height=60 + 22 * df["category"].nunique()`.

### Common ECharts patterns

#### Multi-series charts from long-format data

ECharts has no Vega-style `color=` field, so pivot long-format data (one row per group and x value) into a wide dataframe and draw a series per column. In a selection, `series_name` is the column and `data_indices` are rows of the wide dataframe:

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame(
    {
        "quarter": ["Q1", "Q1", "Q2", "Q2", "Q3", "Q3"],
        "app": ["Web", "Mobile", "Web", "Mobile", "Web", "Mobile"],
        "sessions": [1200, 900, 1800, 1100, 1500, 1400],
    }
)

wide = df.pivot(index="quarter", columns="app", values="sessions").reset_index()
event = st.echarts_chart(
    {
        "legend": {},
        "tooltip": {},
        "dataset": {"source": wide},
        "xAxis": {"type": "category"},
        "yAxis": {},
        "series": [
            {
                "type": "bar",
                "name": app,
                "encode": {"x": "quarter", "y": app},
                "selectedMode": "multiple",
            }
            for app in wide.columns[1:]
        ],
    },
    on_select="rerun",
    key="sessions_chart",
    alt="Quarterly sessions by app, Web peaks in Q2",
)
for s in event.selection.selected:
    st.dataframe(wide.iloc[s["data_indices"]][["quarter", s["series_name"]]])
```

When groups don't share x values (for example, scatter points), keep one base dataset and add a derived dataset per group with `{"transform": {"type": "filter", "config": {"dimension": "app", "=": app}}}`, pointing each series at it with `datasetIndex` and setting `"name": app`. Map a selection back with the same filter in pandas: `df[df["app"] == s["series_name"]].iloc[s["data_indices"]]`.

#### Range bars and Gantt charts

For range bars on a category axis, stack a transparent bar at the low value under a visible bar as tall as the range, with `"stackStrategy": "all"`, so the data stays in `dataset.source`.

For Gantt charts and time-axis lanes, draw items as a `lines` series on `cartesian2d` with a wide, opaque line instead of an unsupported `custom` series. Put string lane names in a category `yAxis.data` (numbers are positions), and set `xAxis.min` and `xAxis.max`, because `lines` doesn't extend the axes and the chart stays empty otherwise:

```python
import pandas as pd
import streamlit as st

runs = pd.DataFrame(
    {
        "shard": ["shard-1", "shard-1", "shard-2"],
        "test": ["auth", "billing", "charts"],
        "start": pd.to_datetime(["2026-12-01 09:00", "2026-12-01 09:12", "2026-12-01 09:04"]),
        "end": pd.to_datetime(["2026-12-01 09:10", "2026-12-01 09:24", "2026-12-01 09:19"]),
    }
)

st.echarts_chart(
    {
        "tooltip": {"formatter": "{b}"},
        "xAxis": {"type": "time", "min": runs["start"].min(), "max": runs["end"].max()},
        "yAxis": {"type": "category", "data": sorted(runs["shard"].unique())},
        "series": [
            {
                "type": "lines",
                "coordinateSystem": "cartesian2d",
                "lineStyle": {"width": 14, "opacity": 1},
                "data": [
                    {
                        "name": r.test,
                        "coords": [[r.start, r.shard], [r.end, r.shard]],
                    }
                    for r in runs.itertuples()
                ],
            }
        ],
    },
    alt="Test runs per shard over time",
)
```

#### Forecast bands (fan charts)

ECharts can't fill between two lines directly. Stack a translucent area with the range width on a hidden line at the lower quantile instead of masking with a background-colored area, which breaks in dark mode. Add another pair with its own `stack` for a nested range:

```python
import pandas as pd
import streamlit as st

forecast = pd.DataFrame(
    {
        "week": pd.date_range("2026-10-05", periods=5, freq="W"),
        "p10": [800, 840, 870, 910, 930],
        "p50": [950, 1020, 1090, 1150, 1210],
        "p90": [1100, 1200, 1310, 1410, 1500],
    }
)

data = forecast.assign(width=forecast["p90"] - forecast["p10"])
band = {
    "type": "line",
    "name": "Forecast",  # Median's name: shares its color and legend entry
    "stack": "band",  # One stack per range
    "stackStrategy": "all",  # Default stacks same-sign values only
    "showSymbol": False,
    "tooltip": {"show": False},  # The median's encode.tooltip lists quantiles
    "lineStyle": {"width": 0},
}

st.echarts_chart(
    {
        "dataset": {"source": data},
        "tooltip": {"trigger": "axis", "valueFormatter": "%,d"},
        "xAxis": {"type": "time"},
        "yAxis": {},
        "series": [
            {**band, "encode": {"x": "week", "y": "p10"}},
            {
                **band,
                "encode": {"x": "week", "y": "width"},
                "areaStyle": {"opacity": 0.2},
            },
            {
                "type": "line",
                "name": "Forecast",
                "showSymbol": False,
                "encode": {"x": "week", "y": "p50", "tooltip": ["p90", "p50", "p10"]},
            },
        ],
    },
    alt="Weekly forecast with an 80% range",
)
```

## Built-in simple charts

The built-in chart commands (`st.line_chart`, `st.bar_chart`, `st.scatter_chart`, and `st.area_chart`) are a one-line shortcut for a quick look at a dataframe on pages without ECharts charts. Use `color` to group series, `stack` to stack bars and areas, `horizontal` and `sort` to arrange bars, and `size` to size scatter points.

```python
import streamlit as st
from vega_datasets import data

df = data.seattle_weather()

st.line_chart(df, x="date", y=["temp_max", "temp_min"], alt="Daily temperatures in Seattle")

precipitation = df.groupby("weather", as_index=False)["precipitation"].sum()
st.bar_chart(precipitation, x="weather", y="precipitation", alt="Total precipitation by weather type")
```

Use clear axis labels instead of abbreviations or raw column names. Skip `x_label` and `y_label` when the column names are already readable. For example, for a dataframe with `dt` and `rev` columns:

```python
# Avoid: cryptic column names without labels
st.line_chart(df, x="dt", y="rev", alt="Monthly revenue trend")

# Prefer: readable labels for cryptic column names
st.line_chart(
    df, x="dt", y="rev", x_label="Date", y_label="Revenue", alt="Monthly revenue trend"
)
```

Move to `st.echarts_chart` when you need a chart title, custom tooltips, dual axes, log scales, annotations, a zoom slider, selections, or a `color` column combined with several `y` columns. The built-in charts don't have these options.

## Altair and Vega-Lite

[Altair](https://altair-viz.github.io/) is installed with Streamlit. Use `st.altair_chart` for what Vega-Lite does better than ECharts: faceting into small multiples, statistical transforms (regression, density, LOESS), and brushing that filters linked charts in the browser without a rerun.

```python
import altair as alt
import streamlit as st
from vega_datasets import data

df = data.stocks()

chart = (
    alt.Chart(df)
    .mark_line()
    .encode(
        x=alt.X("date:T", title=None),
        y=alt.Y("price:Q", title="Price (USD)"),
        tooltip=["date:T", alt.Tooltip("price:Q", format="$,.2f")],
    )
    .properties(width=180, height=150)
    .facet("symbol:N", columns=3)
)
st.altair_chart(chart, alt="Stock prices over time, one panel per company")
```

Altair has no 5,000-row limit in Streamlit because Streamlit sends chart data separately as Arrow, so you don't need `alt.data_transformers.disable_max_rows()`. Calling `chart.to_dict()` or `chart.to_json()` yourself still applies Altair's own limit.

## Chart selections

`st.echarts_chart`, `st.altair_chart`, `st.vega_lite_chart`, `st.plotly_chart`, and `st.pydeck_chart` can return the user's selection to your app when you set `on_select="rerun"` or pass a callback. Each library enables selections differently:

| Command                                    | Enable selections with                                                                                 | Read the selection from                                |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| `st.echarts_chart`                         | `selectedMode` on a series for points, or a `brush` component / `toolbox.feature.brush` for regions    | `event.selection.selected` and `event.selection.areas` |
| `st.altair_chart` and `st.vega_lite_chart` | A named selection parameter, like `alt.selection_point("name")` or `alt.selection_interval("name")`    | `event.selection.<name>`                               |
| `st.plotly_chart`                          | No extra configuration. Use `selection_mode` to limit selections to `"points"`, `"box"`, or `"lasso"`. | `event.selection.points`                               |
| `st.pydeck_chart`                          | An `id` on each selectable layer. Use `selection_mode="multi-object"` to select several objects.       | `event.selection.objects`                              |

For example, clicking bars in `st.echarts_chart` to filter a dataframe:

```python
import pandas as pd
import streamlit as st

visits = pd.DataFrame({"day": ["Mon", "Tue", "Wed"], "visits": [120, 200, 150]})
event = st.echarts_chart(
    {
        "dataset": {"source": visits},
        "xAxis": {"type": "category"},
        "yAxis": {},
        "series": [
            {
                "type": "bar",
                "selectedMode": "multiple",
                "encode": {"x": "day", "y": "visits"},
            }
        ],
    },
    on_select="rerun",
    key="weekday_chart",
    alt="Visits by weekday",
)
rows = [i for group in event.selection.selected for i in group["data_indices"]]
st.dataframe(visits.iloc[rows])
```

And brushing a date range in `st.altair_chart`:

```python
import altair as alt
import streamlit as st
from vega_datasets import data

df = data.seattle_weather()

brush = alt.selection_interval(name="brush", encodings=["x"])
chart = (
    alt.Chart(df)
    .mark_bar()
    .encode(x="date:T", y="precipitation:Q")
    .add_params(brush)
)
event = st.altair_chart(
    chart, on_select="rerun", key="weather_chart", alt="Daily precipitation in Seattle"
)
date_range = event.selection.brush  # {"date": [start, end]} once the user brushes
st.write(date_range)
```

- **ECharts needs selection keys in the spec.** `st.echarts_chart` has no `selection_mode` parameter. With `on_select` alone, the chart never returns a selection and Streamlit logs a warning.
- **Map ECharts indices to the source.** ECharts `data_indices` are series-local and address `dataset.source` rows (without transforms) or `series.data`. With a dataset `filter` transform, they are positions among the filtered rows, so apply the same filter in pandas before indexing. Graph and sankey series report nodes and edges as separate groups (`data_type` `"node"` or `"edge"`), which makes `st.echarts_chart` a great choice for click-through on network and flow charts.
- **Target an axis on an ECharts brush.** Set `"brush": {"xAxisIndex": "all"}` so brushed regions appear in `event.selection.areas`.
- **Set `key` to preserve selections.** Set `key` on ECharts, Altair, Vega-Lite, and pydeck charts to keep a selection when the data changes. Without a key, changing the chart resets the selection. Plotly selections reset whenever the figure changes, even with a key (to keep Plotly zoom, pan, and 3D camera state across reruns, set `fig.update_layout(uirevision="constant")` with a stable `key`).
- **Use client-side interactions when Python doesn't need to know.** Tooltips, legend toggling, ECharts `dataZoom` sliders and `visualMap` filters, and Altair linked brushing all run entirely in the browser with zero Python reruns.
- **Type-annotate selection events.** Import `EChartsState`, `VegaLiteState`, `PlotlyState`, or `PydeckState` from `streamlit.typing`.

For a complete multi-chart dashboard with cross-filtering, URL-bound filters, and parallel fragments, see [Build a cross-filtered dashboard with ECharts](/develop/tutorials/elements/cross-filtered-echarts-dashboard).

## Chart large datasets

Every row in a chart reaches the browser and is processed there. From about 10,000 points per chart, rendering in the browser takes longer than your Python code. Choose the chart command by size:

| Points per chart     | Line                                                              | Scatter                          | Bar                              |
| -------------------- | ----------------------------------------------------------------- | -------------------------------- | -------------------------------- |
| Up to about 10,000   | Any command                                                       | Any command                      | Any command                      |
| 10,000 to 100,000    | `st.echarts_chart` or Vega-based                                  | `st.echarts_chart` or Vega-based | `st.echarts_chart` or Vega-based |
| 100,000 to 1,000,000 | `st.echarts_chart`; add `"sampling": "lttb"` to the densest lines | `st.echarts_chart`               | `st.echarts_chart`               |
| More than 1,000,000  | Aggregate first; `st.echarts_chart` draws up to about 2,000,000   | Aggregate first                  | Aggregate first                  |

- Pre-aggregate in pandas, Polars, or SQL before charting. Vega-Lite transforms like `aggregate` and `bin` also run in the browser, on every row.
- Size charts whose data changes often (filters, live data) by their update cost. When a rerun changes only its data, a Vega-based chart swaps the new rows into its existing view, but Vega still recomputes every row (just under a second at 100,000 rows). Streamlit rebuilds an `on_select` chart without a `key` because new data remounts it. `st.echarts_chart` updates faster, so prefer it from about 50,000 points on frequently changing charts. Reruns that leave a chart's data unchanged cost almost nothing with any command.
- An existing Plotly Express line or scatter figure also holds up to about 1,000,000 points because it switches to WebGL above 1,000 points. A `go.Scatter` trace stays SVG; use `go.Scattergl` for large data.
- For ECharts series that read `dataset`, pass more than about 1,000 rows as a dataframe in `dataset.source`, never as Python lists in `series.data`. Only `dataset.source` is sent as Arrow, so converting a large dataframe to lists makes the chart slower to send, drops the **Show data** table, and leaves the agent API with only raw option values.
- Cache data loading with [`st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data), and isolate charts that refresh on a timer in a [fragment](/develop/concepts/architecture/fragments) with `run_every`.
- When data loads slowly, put the load and the chart inside `with st.skeleton(height=...)` and pass the same height to the skeleton and the chart so the slot keeps its size while loading and cached reruns update the chart in place. For more information, see [Optimizing app performance](/develop/concepts/design/performance).

Streamlit fills in rendering defaults for large charts that you haven't set yourself, so you don't need to configure them by hand:

- Vega-based charts with more than 2,000 per-row marks (points, bars, or `st.line_chart`'s hover points) render to canvas, which exposes only the chart's `alt` name to screen readers. To keep an Altair chart on SVG, use `chart.properties(usermeta={"embedOptions": {"renderer": "svg"}})`.
- For charts without selections, `st.echarts_chart` turns on `"large": True` for scatter series with more than 20,000 points and bar series with more than 2,000 bars, and hides symbols on line series with more than 2,000 points on a value or time axis.

## Plotly and Matplotlib

Don't reach for Plotly or Matplotlib for ordinary 2D charts. `st.echarts_chart` covers them and matches your app better.

- **`st.plotly_chart`** fits when you need what neither ECharts nor Vega-Lite draws: 3D charts (`scatter3d`, `surface`, `mesh3d`, `volume`), scientific traces (violin, ternary, carpet, Smith charts), a tile basemap under a chart, or a Plotly figure you already have. It requires the `plotly` package. Browsers allow only a handful of WebGL contexts per page, so keep WebGL-heavy Plotly charts to a few per page.
- **`st.pyplot`** displays a Matplotlib figure as a static image with no zoom, hover, or selections. It doesn't follow your app's theme, so a default figure is a white box on a dark theme, and it renders on the server on every rerun. Use it only for a figure you already have, or for libraries that only produce Matplotlib output (seaborn, statsmodels, scikit-learn displays). Pass a `Figure`, not an `Axes`: pandas `.plot()` returns an `Axes`, so pass its `.get_figure()` result.

## Maps and diagrams

- **`st.map`** draws points on a basemap that follows your app's theme without an API token. `size` is a radius in meters (default 100), not pixels, so scale a quantity such as population to a sensible radius first. It auto-detects only `lat`/`latitude` and `lon`/`longitude` columns (or their uppercase forms); for other names, pass `latitude=` or `longitude=`, such as `longitude="lng"`. Move to **`st.pydeck_chart`** for polygons, arcs, hexagons, heatmaps, 3D, tooltips, multiple layers, or selections.
- **`st.mermaid_chart`** draws flowcharts, sequence diagrams, entity-relationship models, and other Mermaid diagrams, themed for light and dark mode. A ` ```mermaid ` fence in `st.markdown` works too.
- **`st.graphviz_chart`** is for diagrams that need Graphviz layout engines or clusters. It doesn't theme colors, so set node, edge, and font colors explicitly for dark themes. Prefer `st.mermaid_chart` otherwise.
