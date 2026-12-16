---
title: Release notes
slug: /develop/quick-reference/release-notes
description: A changelog of highlights and fixes for the latest version of Streamlit.
keywords: changelog, release notes, version history
---

# Release notes

This page lists highlights, bug fixes, and known issues for the latest release of Streamlit. If you're looking for information about nightly releases or experimental features, see [Pre-release features](/develop/quick-reference/prerelease).

## Upgrade Streamlit

<Tip>

To upgrade to the latest version of Streamlit, run:

```bash
pip install --upgrade streamlit
```

Breaking changes are extremely rare, so existing apps keep running and gain each release's new features, performance improvements, and security fixes. If you use Streamlit's [agent skills](/develop/api-reference/cli/skills), they update with Streamlit, so your coding agent writes for the version you run. To bring an older app up to date with newer features, ask your coding agent: `/developing-with-streamlit Modernize my app`. For details, see [Modernize an existing app](/develop/concepts/ai-agents/coding-agents#modernize-an-existing-app).

</Tip>

## **Version 1.68.0 (latest)**

_Release date: December 1, 2026_

**Highlights**

- 📐 Introducing dividers for layouts! [`st.columns`](/develop/api-reference/layout/st.columns) has a new `divider` parameter that draws a vertical line between columns, a lighter alternative to bordered columns. [`st.divider`](/develop/api-reference/text/st.divider) has a new `gap` parameter to control the space above and below the rule ([#18094](https://github.com/streamlit/streamlit/pull/18094), [#13145](https://github.com/streamlit/streamlit/issues/13145), [#18107](https://github.com/streamlit/streamlit/pull/18107), [#16859](https://github.com/streamlit/streamlit/issues/16859)).

**Notable Changes**

- 🖼 [`st.logo`](/develop/api-reference/media/st.logo) accepts a pixel value for `size` and has a new `icon_size` parameter, so you can size the sidebar logo and the header logo separately. A wide header logo that has no `icon_image` now scales down to the sidebar's minimum width ([#18108](https://github.com/streamlit/streamlit/pull/18108), [#12084](https://github.com/streamlit/streamlit/issues/12084)).
- ⏱ [`st.datetime_input`](/develop/api-reference/widgets/st.datetime_input) accepts `step` values down to one second, matching `st.time_input`. When `step` isn't a whole number of minutes, the widget shows a seconds field and returns seconds ([#17962](https://github.com/streamlit/streamlit/pull/17962)).
- 🍪 The new [`server.xsrfCookiePartitioned`](/develop/api-reference/configuration/config.toml#server) configuration option marks the XSRF cookie as `Partitioned`, which keeps `st.file_uploader` working when your app is embedded in a cross-site iframe in browsers that block third-party cookies ([#17886](https://github.com/streamlit/streamlit/pull/17886)).
- 🔌 [`st.connection("snowflake")`](/develop/api-reference/connections/st.connection) falls back to the Snowflake container environment when nothing else configures it, so apps running in a Snowflake container connect without extra setup ([#18118](https://github.com/streamlit/streamlit/pull/18118)).
- 🔄 Streamlit updates outdated global installs of the `developing-with-streamlit` agent skill when an app starts with `streamlit run`, so you no longer need to rerun `streamlit skills --global` after upgrading ([#18019](https://github.com/streamlit/streamlit/pull/18019)).
- 🧪 AppTest has a new `at.bottom` property for elements in `st.bottom`. The `.options` of `st.pills` and `st.segmented_control` now include a leading icon in each label, and `set_value` raises an `AppTestError` for a value that matches no option instead of silently keeping the default ([#18069](https://github.com/streamlit/streamlit/pull/18069)).

**Other Changes**

- ⚡ New sessions start faster when file watching is on, because Streamlit scans module paths once and shares the result across sessions ([#18162](https://github.com/streamlit/streamlit/pull/18162)).
- 📖 The `server.trustedUserHeaders` configuration option is now visible in `streamlit config show` and the generated configuration docs ([#17994](https://github.com/streamlit/streamlit/pull/17994)).
- 📚 The docs for [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart) state that Streamlit bundles Apache ECharts 6.1 ([#18000](https://github.com/streamlit/streamlit/pull/18000)).
- 🤖 The bundled `developing-with-streamlit` agent skill has new dashboard, compute, act, and chat-and-agent app templates, plus guidance on layouts, layout-first loading with skeletons, and modernizing existing apps. It now recommends `st.echarts_chart` as the default chart command ([#17687](https://github.com/streamlit/streamlit/pull/17687), [#17946](https://github.com/streamlit/streamlit/pull/17946), [#17955](https://github.com/streamlit/streamlit/pull/17955), [#17958](https://github.com/streamlit/streamlit/pull/17958), [#17959](https://github.com/streamlit/streamlit/pull/17959), [#17966](https://github.com/streamlit/streamlit/pull/17966), [#18003](https://github.com/streamlit/streamlit/pull/18003), [#18006](https://github.com/streamlit/streamlit/pull/18006), [#18008](https://github.com/streamlit/streamlit/pull/18008), [#18064](https://github.com/streamlit/streamlit/pull/18064), [#18106](https://github.com/streamlit/streamlit/pull/18106)).
- 🐛 Bug fix: Elements from a fragment rerun that starts right after another rerun no longer remain on the page ([#17718](https://github.com/streamlit/streamlit/pull/17718)).
- 🦋 Bug fix: The server serves static assets correctly when the static directory path starts with `//` ([#17767](https://github.com/streamlit/streamlit/pull/17767)).
- 🪲 Bug fix: Printed dataframes and `st.table` elements split across pages instead of leaving a blank region in bordered cards ([#17854](https://github.com/streamlit/streamlit/pull/17854)).
- 🐜 Bug fix: [`st.image`](/develop/api-reference/media/st.image) raises a clear exception for unsupported image formats, such as EPS and WMF/EMF ([#17868](https://github.com/streamlit/streamlit/pull/17868)).
- 🐝 Bug fix: Background cache refreshes no longer run the cached function twice for a single stale entry ([#17878](https://github.com/streamlit/streamlit/pull/17878)).
- 🐞 Bug fix: `st.echarts_chart` converts NumPy and pandas scalars anywhere in the chart option, not only in `dataset.source` ([#17889](https://github.com/streamlit/streamlit/pull/17889)).
- 🕷️ Bug fix: A container with `height="stretch"` inside `grid.cell()` fills content-height rows of [`st.grid`](/develop/api-reference/layout/st.grid) ([#17891](https://github.com/streamlit/streamlit/pull/17891)).
- 🪳 Bug fix: A message without a delta path is dropped and logged instead of blanking the whole app ([#17899](https://github.com/streamlit/streamlit/pull/17899)).
- 🪰 Bug fix: Named `{@column}` tooltip placeholders work on `st.echarts_chart` pie and funnel charts ([#17906](https://github.com/streamlit/streamlit/pull/17906)).
- 🦠 Bug fix: `st.echarts_chart` `visualMap` colors and margins work correctly under the Streamlit theme ([#17907](https://github.com/streamlit/streamlit/pull/17907)).
- 🦟 Bug fix: `st.echarts_chart` bars round their outer end to match the theme's `baseRadius` ([#17915](https://github.com/streamlit/streamlit/pull/17915)).
- 🦂 Bug fix: Open tertiary `st.popover` and `st.menu_button` triggers keep enough text contrast in the dark theme ([#17916](https://github.com/streamlit/streamlit/pull/17916)).
- 🦗 Bug fix: `with st.skeleton()` fills the slot its content will occupy, and spinners inside it label the skeleton instead of adding a second loading indicator ([#17920](https://github.com/streamlit/streamlit/pull/17920)).
- 🕸️ Bug fix: `st.cache_data` and `st.cache_resource` no longer return one `PIL.Image`'s cached result for a different image that has the same pixel data ([#17921](https://github.com/streamlit/streamlit/pull/17921)).
- 🐌 Bug fix: Cross-origin WebSocket origin checks no longer stall the server on hosts without outbound internet access ([#17923](https://github.com/streamlit/streamlit/pull/17923)).
- 🦎 Bug fix: Standalone `st.skeleton` keeps the previous content mounted on reruns and covers it only after half a second, so cached reruns no longer flash a skeleton ([#17924](https://github.com/streamlit/streamlit/pull/17924)).
- 🦀 Bug fix: Directory secrets reload when mounted secret files rotate, as they do in Kubernetes and Snowpark Container Services ([#17944](https://github.com/streamlit/streamlit/pull/17944)).
- 👽 Bug fix: `st.menu_button` and `st.popover` hide the chevron when a menu-style icon is passed through `icon` with an empty label ([#17954](https://github.com/streamlit/streamlit/pull/17954)).
- 👻 Bug fix: `st.date_input` bound to query parameters rejects URL ranges whose start date is after the end date ([#17960](https://github.com/streamlit/streamlit/pull/17960), [#17957](https://github.com/streamlit/streamlit/issues/17957)).
- 🐛 Bug fix: Disabled placeholders in text-based input widgets use a consistent faded color ([#17963](https://github.com/streamlit/streamlit/pull/17963)).
- 🦋 Bug fix: A dialog opened from a fragment reopens after the user dismissed a dialog opened by the main script ([#17967](https://github.com/streamlit/streamlit/pull/17967)).
- 🪲 Bug fix: Solid layers in `st.pydeck_chart` that omit a color use the theme's primary color instead of black. Set the color explicitly if you want the old look ([#17972](https://github.com/streamlit/streamlit/pull/17972), [#12805](https://github.com/streamlit/streamlit/issues/12805)).
- 🐜 Bug fix: `st.echarts_chart` marker lines and points no longer replay their entry animation on every rerun ([#17980](https://github.com/streamlit/streamlit/pull/17980)).
- 🐝 Bug fix: Sessions opened after a source file changes no longer import the stale module ([#17981](https://github.com/streamlit/streamlit/pull/17981)).
- 🐞 Bug fix: `st.switch_page` no longer raises an error when the URL holds a value for a widget bound with `bind="query-params"` ([#17982](https://github.com/streamlit/streamlit/pull/17982)).
- 🕷️ Bug fix: Resetting a widget from a callback no longer logs the duplicate-state warning ([#17983](https://github.com/streamlit/streamlit/pull/17983)).
- 🪳 Bug fix: Charts in `st.columns` that stack in print fit their card instead of leaving an empty strip ([#17984](https://github.com/streamlit/streamlit/pull/17984)).
- 🪰 Bug fix: Saving a helper module with `server.runOnSave` enabled no longer crashes reruns in other sessions with a `KeyError` during import ([#17985](https://github.com/streamlit/streamlit/pull/17985)).
- 🦠 Bug fix: `st.echarts_chart` charts wait for theme fonts before their first layout, and the Streamlit theme styles marks, heatmap gaps, and area fills ([#17986](https://github.com/streamlit/streamlit/pull/17986)).
- 🦟 Bug fix: [`st.slider`](/develop/api-reference/widgets/st.slider) accepts a mix of int and float arguments and treats them as a float slider ([#17990](https://github.com/streamlit/streamlit/pull/17990)).
- 🦂 Bug fix: Icon-only `st.menu_button` and `st.popover` triggers with a menu-style icon have an accessible name that screen readers announce ([#17991](https://github.com/streamlit/streamlit/pull/17991)).
- 🦗 Bug fix: AppTest reruns only the changed fragment or dialog when you use a widget inside an `@st.dialog` or fragment ([#17997](https://github.com/streamlit/streamlit/pull/17997), [#9786](https://github.com/streamlit/streamlit/issues/9786)).
- 🕸️ Bug fix: `st.echarts_chart` tooltips match the corner radius and background opacity of Vega-Lite tooltips ([#17998](https://github.com/streamlit/streamlit/pull/17998)).
- 🐌 Bug fix: `st.metric`, `st.slider`, and `st.echarts_chart` tooltips drop `.00` from whole amounts in the `"dollar"`, `"euro"`, and `"accounting"` formats ([#17999](https://github.com/streamlit/streamlit/pull/17999)).
- 🦎 Bug fix: `st.echarts_chart` reports the correct brush selection after the data changes and shows the right rows in "Show data" for multi-dataset charts ([#18002](https://github.com/streamlit/streamlit/pull/18002)).
- 🦀 Bug fix: The agent API accepts a single string as a `query_params` value ([#18010](https://github.com/streamlit/streamlit/pull/18010)).
- 👽 Bug fix: AppTest parses `st.echarts_chart` as a typed element, so `at.echarts_chart[0].spec` returns the chart option as a dict ([#18012](https://github.com/streamlit/streamlit/pull/18012)).
- 👻 Bug fix: Streamlit number formats such as `"percent"` and `"compact"` work in `st.echarts_chart` axis and series label formatters ([#18016](https://github.com/streamlit/streamlit/pull/18016), [#17888](https://github.com/streamlit/streamlit/issues/17888)).
- 🐛 Bug fix: Resizing a pixel-height `st.dataframe` or `st.data_editor` also resizes its container, so it no longer covers the elements below it ([#18022](https://github.com/streamlit/streamlit/pull/18022), [#18018](https://github.com/streamlit/streamlit/issues/18018)).
- 🦋 Bug fix: A widget that a rerun replaces is hidden right after the user clicks it, instead of staying interactive until the run ends ([#18072](https://github.com/streamlit/streamlit/pull/18072), [#18066](https://github.com/streamlit/streamlit/issues/18066)).
- 🪲 Bug fix: Streamlit creates no file watchers when `server.fileWatcherType` is `"none"`, including for reconnecting sessions ([#18087](https://github.com/streamlit/streamlit/pull/18087), [#17856](https://github.com/streamlit/streamlit/issues/17856)).
- 🐜 Bug fix: `st.divider` has equal space above and below the rule ([#18093](https://github.com/streamlit/streamlit/pull/18093), [#12265](https://github.com/streamlit/streamlit/issues/12265)).
- 🐝 Bug fix: Chart text and line colors derive from the theme's `textColor`, so a custom `textColor` applies to all chart text ([#18143](https://github.com/streamlit/streamlit/pull/18143), [#12425](https://github.com/streamlit/streamlit/issues/12425)).
- 🐞 Bug fix: Streamlit logs a short message instead of a full traceback when it falls back for a dataframe that isn't Arrow-compatible ([#18157](https://github.com/streamlit/streamlit/pull/18157)).
- 🕷️ Bug fix: The `NumberColumn` cell editor in `st.data_editor` refuses input it can't parse instead of silently dropping characters ([#18160](https://github.com/streamlit/streamlit/pull/18160), [#18071](https://github.com/streamlit/streamlit/issues/18071)).
- 🪳 Bug fix: `st.query_params.from_dict` restores your query parameters when it fails and no longer removes parameters bound to a widget ([#18164](https://github.com/streamlit/streamlit/pull/18164), [#18146](https://github.com/streamlit/streamlit/issues/18146)).

## Older versions of Streamlit

- [2026 release notes](/develop/quick-reference/release-notes/2026)
- [2025 release notes](/develop/quick-reference/release-notes/2025)
- [2024 release notes](/develop/quick-reference/release-notes/2024)
- [2023 release notes](/develop/quick-reference/release-notes/2023)
- [2022 release notes](/develop/quick-reference/release-notes/2022)
- [2021 release notes](/develop/quick-reference/release-notes/2021)
- [2020 release notes](/develop/quick-reference/release-notes/2020)
- [2019 release notes](/develop/quick-reference/release-notes/2019)
