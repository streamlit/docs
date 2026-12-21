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

## **Version 1.69.0 (latest)**

_Release date: December 21, 2026_

**Highlights**

- 🧩 Introducing [`st.card`](/develop/api-reference/layout/st.card), a titled container for dashboards. A card has a header with an icon, label, caption, and help tooltip, a body for any elements, and an optional `elevated` style with a drop shadow. Write to `card.header_extras` to add compact controls or status chips to the right side of the header ([#18124](https://github.com/streamlit/streamlit/pull/18124), [#18265](https://github.com/streamlit/streamlit/pull/18265), [#18282](https://github.com/streamlit/streamlit/pull/18282), [#18354](https://github.com/streamlit/streamlit/pull/18354), [#18420](https://github.com/streamlit/streamlit/pull/18420), [#18423](https://github.com/streamlit/streamlit/pull/18423)).
- 📅 [`st.date_input`](/develop/api-reference/widgets/st.date_input) has new `enabled_dates` and `disabled_dates` parameters that let you allow or block specific dates and weekdays, for both single dates and ranges. A new `quick_select_options` parameter lets you define your own quick-select presets ([#18144](https://github.com/streamlit/streamlit/pull/18144), [#18163](https://github.com/streamlit/streamlit/pull/18163), [#18355](https://github.com/streamlit/streamlit/pull/18355), [#12331](https://github.com/streamlit/streamlit/issues/12331)).
- 📏 Button-like commands have a new `size` parameter with `"small"`, `"medium"`, and `"large"` options, so you can fit them into dense layouts such as toolbars, dashboards, and card headers. It is available on [`st.button`](/develop/api-reference/widgets/st.button), `st.download_button`, `st.form_submit_button`, `st.link_button`, [`st.popover`](/develop/api-reference/layout/st.popover), [`st.menu_button`](/develop/api-reference/widgets/st.menu_button), [`st.pills`](/develop/api-reference/widgets/st.pills), and [`st.segmented_control`](/develop/api-reference/widgets/st.segmented_control) ([#18122](https://github.com/streamlit/streamlit/pull/18122), [#18218](https://github.com/streamlit/streamlit/pull/18218), [#18241](https://github.com/streamlit/streamlit/pull/18241), [#18419](https://github.com/streamlit/streamlit/pull/18419)).

**Notable Changes**

- 🔄 [`st.set_page_config`](/develop/api-reference/configuration/st.set_page_config) has a new `run_every` parameter that refreshes the whole page on a timer, without blocking the app or installing `streamlit-autorefresh` ([#18373](https://github.com/streamlit/streamlit/pull/18373), [#10485](https://github.com/streamlit/streamlit/issues/10485)).
- 🚪 [`st.App`](/develop/api-reference/server/st.app) accepts a zero-argument callable as its entrypoint, like `st.Page`. This lets a single Python file define both your ASGI app and your UI ([#18381](https://github.com/streamlit/streamlit/pull/18381)).
- 🔑 You can customize the query parameters that `st.logout()` sends to your OIDC provider with the new `logout_params` setting in `secrets.toml`. This fixes logout for AWS Cognito and lets Microsoft Entra skip its account picker ([#18469](https://github.com/streamlit/streamlit/pull/18469)).
- 🔐 The `client.disableDataExport` configuration option now also blocks chart and diagram image downloads, copy actions, and copy and cut in `st.data_editor` ([#18053](https://github.com/streamlit/streamlit/pull/18053)).
- 🤖 The startup banner prints the Agent API OpenAPI and MCP server URLs when `server.enableAgentApi` is on, and Streamlit recommends `streamlit skills` in headless runs and after errors ([#18335](https://github.com/streamlit/streamlit/pull/18335), [#18468](https://github.com/streamlit/streamlit/pull/18468)).
- 🧪 AppTest has a new `at.card` property for `st.card` containers ([#18124](https://github.com/streamlit/streamlit/pull/18124)).
- 📦 Streamlit installs `watchdog` on macOS, so file watching is event-based out of the box and the install banner is gone. The optional `orjson` dependency is removed from the `charts` and `performance` extras ([#18368](https://github.com/streamlit/streamlit/pull/18368), [#18313](https://github.com/streamlit/streamlit/pull/18313)).

**Other Changes**

- 🐛 Bug fix: `st.login` no longer leaves the app stuck on the loading screen when the identity provider returns large tokens, such as many group claims ([#17114](https://github.com/streamlit/streamlit/pull/17114), [#14290](https://github.com/streamlit/streamlit/issues/14290), [#16569](https://github.com/streamlit/streamlit/issues/16569)).
- 🦋 Bug fix: `st.login` supports Microsoft Entra multi-tenant issuers (`common` and `organizations`) ([#18472](https://github.com/streamlit/streamlit/pull/18472), [#11391](https://github.com/streamlit/streamlit/issues/11391)).
- 🪲 Bug fix: `st.App.run()` and ASGI-served `st.App` apps honor `STREAMLIT_*` environment variables, like `streamlit run` ([#18176](https://github.com/streamlit/streamlit/pull/18176), [#17329](https://github.com/streamlit/streamlit/issues/17329)).
- 🐜 Bug fix: Streamlit lets uvicorn pick the WebSocket protocol, so mounted ASGI WebSocket sub-apps work on affected uvicorn versions ([#18393](https://github.com/streamlit/streamlit/pull/18393), [#18389](https://github.com/streamlit/streamlit/issues/18389)).
- 🐝 Bug fix: Fixed-height containers keep their height and overflow when printing ([#18189](https://github.com/streamlit/streamlit/pull/18189), [#18181](https://github.com/streamlit/streamlit/issues/18181)).
- 🐞 Bug fix: The calendar in `st.date_input` and `st.datetime_input` shows the month or year as plain text when `min_value` and `max_value` leave only one choice ([#18232](https://github.com/streamlit/streamlit/pull/18232)).
- 🕷️ Bug fix: Copying works again in `st.date_input` and `st.datetime_input`, and you can paste a range from either half of a range field. `st.time_input` also supports copying ([#18267](https://github.com/streamlit/streamlit/pull/18267), [#18269](https://github.com/streamlit/streamlit/pull/18269), [#18263](https://github.com/streamlit/streamlit/issues/18263)).
- 🪳 Bug fix: A same-page [`st.page_link`](/develop/api-reference/widgets/st.page_link) updates the browser URL with its `query_params` ([#18352](https://github.com/streamlit/streamlit/pull/18352), [#18316](https://github.com/streamlit/streamlit/issues/18316)).
- 🪰 Bug fix: Page navigation updates the UI right away instead of waiting for a server round trip ([#18374](https://github.com/streamlit/streamlit/pull/18374)).
- 🦠 Bug fix: The tooltip for `st.Page(help=...)` in built-in navigation waits 1.5 seconds before it opens, which reduces accidental popups ([#18394](https://github.com/streamlit/streamlit/pull/18394)).
- 🦟 Bug fix: `st.data_editor` no longer writes edits back into the Series, Index, array, or other object you passed in ([#18430](https://github.com/streamlit/streamlit/pull/18430)).
- 🦂 Bug fix: [`st.metric`](/develop/api-reference/data/st.metric) shows a string delta made only of zeros, such as `"+0.0 pts"` or `"0%"`, in gray with no arrow, like the number `0` ([#18434](https://github.com/streamlit/streamlit/pull/18434), [#17835](https://github.com/streamlit/streamlit/issues/17835)).
- 🦗 Bug fix: Query telemetry no longer delays the start of each run in hosting environments that replace `get_active_session` ([#18454](https://github.com/streamlit/streamlit/pull/18454)).
- 🕸️ Bug fix: An open `st.popover` closes when you click another tab or a widget outside it ([#18455](https://github.com/streamlit/streamlit/pull/18455), [#17901](https://github.com/streamlit/streamlit/issues/17901)).
- 🐌 Bug fix: `st.video`, `st.audio`, `st.pdf`, and `pathlib.Path` inputs to `st.html` and `st.iframe` raise a clear error for Windows network paths ([#18467](https://github.com/streamlit/streamlit/pull/18467)).
- 🦎 Bug fix: Vega chart tooltips no longer stay frozen on screen when you scroll on a touch device ([#18470](https://github.com/streamlit/streamlit/pull/18470)).
- 👽 Bug fix: Dragging to resize a fixed-height `st.dataframe` no longer starts a text selection or a native drag ([#18332](https://github.com/streamlit/streamlit/pull/18332)).
- 🦀 Bug fix: [`st.echarts_chart`](/develop/api-reference/charts/st.echarts_chart) with `height="stretch"` fits inside fixed-height parents, such as grid cells, cards, and containers ([#18481](https://github.com/streamlit/streamlit/pull/18481)).
- 📖 The docstrings clarify when widgets can be cleared with `value=None`, how column pinning behaves, how cache TTL eviction works, which features are unavailable for lazy `st.dataframe`, and how to open an `st.dialog` from a widget callback ([#18475](https://github.com/streamlit/streamlit/pull/18475), [#18388](https://github.com/streamlit/streamlit/pull/18388), [#18384](https://github.com/streamlit/streamlit/pull/18384), [#18451](https://github.com/streamlit/streamlit/pull/18451)).
- 🧠 The bundled `developing-with-streamlit` agent skill uses `st.card` in its templates, installs Streamlit before coding, loads fewer tokens per task, and has clearer guidance on caching, connections, navigation, layout, and testing ([#18367](https://github.com/streamlit/streamlit/pull/18367), [#18403](https://github.com/streamlit/streamlit/pull/18403), [#18405](https://github.com/streamlit/streamlit/pull/18405), [#18424](https://github.com/streamlit/streamlit/pull/18424), [#18437](https://github.com/streamlit/streamlit/pull/18437)).

## Older versions of Streamlit

- [2026 release notes](/develop/quick-reference/release-notes/2026)
- [2025 release notes](/develop/quick-reference/release-notes/2025)
- [2024 release notes](/develop/quick-reference/release-notes/2024)
- [2023 release notes](/develop/quick-reference/release-notes/2023)
- [2022 release notes](/develop/quick-reference/release-notes/2022)
- [2021 release notes](/develop/quick-reference/release-notes/2021)
- [2020 release notes](/develop/quick-reference/release-notes/2020)
- [2019 release notes](/develop/quick-reference/release-notes/2019)
