---
title: Share one brand theme across multiple apps
slug: /develop/tutorials/configuration-and-theming/shared-org-theme
description: Centralize your organization's colors, light and dark chart palettes, custom fonts, and logo in one remote brand-theme.toml file referenced with [theme] base = "https://..." across every app and coding agent.
keywords: shared theme, brand theme, theme.base, remote theme, chartCategoricalColors, chartSequentialColors, fontFaces, st.logo, streamlit skills, AGENTS.md, multi-app branding
---

# Share one brand theme across multiple apps

When dozens of teams and coding agents build Streamlit apps across your organization, copying `.streamlit/config.toml` into every repository quickly leads to inconsistent colors, charts, and fonts.

Instead, you can publish **one central `brand-theme.toml`** (on internal static hosting, a shared Git repository, or a local path) and let every app inherit it in two lines with `[theme] base = "https://..."`.

## Applied concepts

- Publish a reusable `brand-theme.toml` with light and dark modes, brand chart palettes (`chartCategoricalColors`, `chartSequentialColors`, `chartDivergingColors`), and custom fonts (`[[theme.fontFaces]]`).
- Inherit the brand theme in any app with `[theme] base = "https://..."` and apply per-app layout overrides without touching CSS.
- Display a responsive brand logo with [`st.logo`](/develop/api-reference/media/st.logo) (`size=` and `icon_size=`).
- Pair the shared theme with [`streamlit skills`](/develop/api-reference/cli/skills) and an `AGENTS.md` instruction so coding agents apply your brand automatically.

## Prerequisites

- This tutorial requires the following version of Streamlit:

  ```text
  streamlit>=1.68.0
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [Customize your theme](/develop/concepts/configuration/theming).

## Step 1: Create one central `brand-theme.toml`

Store cross-app brand tokens — colors, typography, radii, and light/dark chart palettes — in a single TOML file that you host at a stable internal URL (for example `https://assets.example.com/streamlit/brand-theme.toml`) or commit to a shared monorepo path.

<Note>

If a single-mode `brand-theme.toml` sets `[theme] base`, it must be `"light"` or `"dark"` (not another file or URL). When you define both `[theme.light]` and `[theme.dark]`, each variant starts from its matching built-in theme, so `[theme] base` can be omitted. Keep `[theme]`-only keys such as `fontFaces`, `baseFontSize`, and `showSidebarBorder` directly under `[theme]`, and place mode-specific colors under `[theme.light]` and `[theme.dark]`. Sequential and diverging chart palettes must contain **exactly 10 colors**.

</Note>

Create `brand-theme.toml`:

```toml
# brand-theme.toml — published once for the entire organization

[theme]
baseRadius = "0.5rem"
baseFontSize = 15
font = "Inter:https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"
headingFont = "Inter:https://fonts.googleapis.com/css2?family=Inter:wght@600;700&display=swap"
codeFont = "'JetBrains Mono':https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap"

# Optional: self-hosted font files (requires [server] enableStaticServing = true in the app)
# [[theme.fontFaces]]
# family = "AcmeSans"
# url = "app/static/AcmeSans-Regular.woff2"
# weight = 400

[theme.light]
primaryColor = "#1D4ED8"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F8FAFC"
textColor = "#0F172A"
borderColor = "#CBD5E1"
linkColor = "#1D4ED8"
dataframeHeaderBackgroundColor = "#F1F5F9"
dataframeHeaderTextColor = "#0F172A"
chartCategoricalColors = [
  "#1D4ED8",
  "#0D9488",
  "#D97706",
  "#7C3AED",
  "#DC2626",
  "#475569",
]
# Sequential and diverging palettes require exactly 10 colors
chartSequentialColors = [
  "#EFF6FF",
  "#DBEAFE",
  "#BFDBFE",
  "#93C5FD",
  "#60A5FA",
  "#3B82F6",
  "#2563EB",
  "#1D4ED8",
  "#1E40AF",
  "#1E3A8A",
]
# Diverging palettes apply to Altair, Vega-Lite, and Plotly (ECharts ignores chartDivergingColors)
chartDivergingColors = [
  "#991B1B",
  "#DC2626",
  "#F87171",
  "#FCA5A5",
  "#FEE2E2",
  "#DBEAFE",
  "#93C5FD",
  "#3B82F6",
  "#1D4ED8",
  "#1E3A8A",
]

[theme.dark]
primaryColor = "#3B82F6"
backgroundColor = "#0B1120"
secondaryBackgroundColor = "#1E293B"
textColor = "#F8FAFC"
borderColor = "#334155"
linkColor = "#93C5FD"
dataframeHeaderBackgroundColor = "#1E293B"
dataframeHeaderTextColor = "#F8FAFC"
chartCategoricalColors = [
  "#60A5FA",
  "#2DD4BF",
  "#FBBF24",
  "#A78BFA",
  "#F87171",
  "#94A3B8",
]
chartSequentialColors = [
  "#172554",
  "#1E3A8A",
  "#1E40AF",
  "#1D4ED8",
  "#2563EB",
  "#3B82F6",
  "#60A5FA",
  "#93C5FD",
  "#BFDBFE",
  "#DBEAFE",
]
chartDivergingColors = [
  "#7F1D1D",
  "#B91C1C",
  "#EF4444",
  "#F87171",
  "#FCA5A5",
  "#93C5FD",
  "#60A5FA",
  "#3B82F6",
  "#2563EB",
  "#1D4ED8",
]
```

Defining both `[theme.light]` and `[theme.dark]` keeps the light/dark appearance toggle enabled in the app settings menu while preserving brand consistency in both modes.

## Step 2: Inherit the brand theme in every app

In each app's `.streamlit/config.toml`, point `base` to the hosted URL (or a local path relative to the directory where you run `streamlit run`):

```toml
# .streamlit/config.toml
[theme]
base = "https://assets.example.com/streamlit/brand-theme.toml"
# Local monorepo alternative:
# base = "shared/brand-theme.toml"

# Optional per-app layout overrides (keep brand colors in the shared file)
paddingTop = "1.5rem"
paddingBottom = "2rem"
```

When you update `brand-theme.toml`, every app referencing it picks up the new colors, fonts, table headers, and chart palettes without per-repo edits. Values set in an app's own `.streamlit/config.toml`, environment variables, or CLI flags still override the base file.

<Tip>

Use approved HTTPS hosts for remote `theme.base` and Google Fonts URLs. In air-gapped or private environments, host `brand-theme.toml` on an internal web server or commit it to your base Docker image, and self-host font files using `[[theme.fontFaces]]` with `[server] enableStaticServing = true`.

</Tip>

## Step 3: Add a themed app with `st.logo`

Create `app.py` to verify that buttons, date inputs, tables, `st.echarts_chart`, and `st.logo` all inherit the shared theme automatically — with zero custom CSS:

```python
from datetime import date
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Regional KPI summary", layout="wide")

# Use an image path/URL or Material icon; omit alt= because st.logo has no alt parameter
st.logo(
    ":material/analytics:",
    size="large",
    icon_image=":material/analytics:",
    icon_size="medium",
)

st.title("Regional KPI summary")

with st.sidebar:
    as_of = st.date_input("As-of date", value=date(2026, 12, 1))
    st.caption(f"Showing figures through {as_of:%b %d, %Y}")

data = pd.DataFrame(
    {
        "region": ["Americas", "EMEA", "APAC", "LATAM"],
        "actual": [480_000, 340_000, 290_000, 175_000],
        "target": [450_000, 350_000, 270_000, 160_000],
    }
)

st.echarts_chart(
    {
        "legend": {},
        "tooltip": {"trigger": "axis", "valueFormatter": "dollar"},
        "dataset": {"source": data},
        "xAxis": {"type": "category"},
        "yAxis": {"type": "value", "axisLabel": {"formatter": "compact"}},
        "series": [
            {"type": "bar", "name": "Actual", "encode": {"x": "region", "y": "actual"}},
            {"type": "bar", "name": "Target", "encode": {"x": "region", "y": "target"}},
        ],
    },
    alt="Actual versus target revenue across four regions",
)

st.dataframe(
    data,
    column_config={
        "actual": st.column_config.NumberColumn("Actual", format="$%.0f"),
        "target": st.column_config.NumberColumn("Target", format="$%.0f"),
    },
    hide_index=True,
    alt="Regional actual and target revenue table",
)
```

Notice that `st.echarts_chart` uses `chartCategoricalColors` from your shared theme automatically — no per-chart color arrays needed.

## Step 4: Standardize coding agents with `streamlit skills` and `AGENTS.md`

Install Streamlit's bundled agent skills in your repository so coding agents follow current Streamlit theming and layout patterns:

```bash
streamlit skills
```

Then add a short section to your repository's `AGENTS.md` (or `CLAUDE.md`) so every agent-generated app inherits your organization's theme and avoids ad-hoc CSS:

````markdown
## Streamlit theming rules

- Every Streamlit app must inherit the shared organization theme in `.streamlit/config.toml`:
  ```toml
  [theme]
  base = "https://assets.example.com/streamlit/brand-theme.toml"
  ```
- Do not inject custom `<style>` CSS via `st.html` or `st.markdown(..., unsafe_allow_html=True)` for colors, fonts, or `.block-container` padding.
- Use `theme.paddingTop` and `theme.paddingBottom` for denser dashboard layouts instead of CSS overrides.
- Keep `theme="streamlit"` on `st.echarts_chart` and do not hardcode per-chart brand colors.
````

Run your app with `streamlit run app.py` and toggle **Settings → Appearance** between Light and Dark to verify both modes stay on-brand.
