---
title: Additional Streamlit features
slug: /get-started/fundamentals/additional-features
description: Explore additional Streamlit features including theming, multipage apps, fragments, custom components, AI coding skills, and advanced UI customization options.
keywords: additional features, theming, multipage apps, fragments, custom components, UI customization, advanced features, streamlit extras, ai skills, ai agents, coding agents, agent skills, mcp
---

# Additional Streamlit features

So you've read all about Streamlit's [Basic concepts](/get-started/fundamentals/main-concepts) and gotten a taste of caching and Session State in [Advanced concepts](/get-started/fundamentals/advanced-concepts). But what about the bells and whistles? Here's a quick look at some extra features to take your app to the next level.

## Theming

Streamlit supports Light and Dark themes out of the box. Streamlit will first
check if the user viewing an app has a Light or Dark mode preference set by
their operating system and browser. If so, then that preference will be used.
Otherwise, the Light theme is applied by default.

You can also change the active theme from the app menu (⋮) in the upper-right
corner of your app. Choose "System", "Light", or "Dark".

Want to add your own theme to an app? Define it by
[setting config options](/develop/concepts/configuration)
in the `[theme]` config section. After you've defined a theme for your app, it
will be applied by default instead of the included Light and Dark themes. To let
viewers switch between light and dark versions of your custom theme, define them
in the `[theme.light]` and `[theme.dark]` config sections.

More information about the options available when defining a theme can be found
in the [theme option documentation](/develop/concepts/configuration/theming). To
learn more about specific options, see
[Customize colors and borders](/develop/concepts/configuration/theming-customize-colors-and-borders)
and [Customize fonts](/develop/concepts/configuration/theming-customize-fonts).

<Tip>

To experiment with different theme colors, edit your `config.toml` file while
your app is running. Turn on "Auto rerun" in the app menu, or click "Always
rerun" when Streamlit detects the change, and watch as your app reruns with the
new theme colors applied.

</Tip>

## Pages

As apps grow large, it becomes useful to organize them into multiple pages. This makes the app easier to manage as a developer and easier to navigate as a user. Streamlit provides a powerful way to create multipage apps using [`st.Page`](/develop/api-reference/navigation/st.page) and [`st.navigation`](/develop/api-reference/navigation/st.navigation). Just create your pages and connect them with navigation as follows:

1. Create an entry point script that defines and connects your pages
2. Create separate Python files for each page's content
3. Use [`st.Page`](/develop/api-reference/navigation/st.page) to define your pages and [`st.navigation`](/develop/api-reference/navigation/st.navigation) to connect them

Here's an example of a three-page app:

<details open>
<summary><code>streamlit_app.py</code></summary>

```python
import streamlit as st

# Define the pages
main_page = st.Page("main_page.py", title="Main Page", icon="🎈")
page_2 = st.Page("page_2.py", title="Page 2", icon="❄️")
page_3 = st.Page("page_3.py", title="Page 3", icon="🎉")

# Set up navigation
pg = st.navigation([main_page, page_2, page_3])

# Run the selected page
pg.run()
```

</details>

<details open>
<summary><code>main_page.py</code></summary>

```python
import streamlit as st

# Main page content
st.markdown("# Main page 🎈")
st.sidebar.markdown("# Main page 🎈")
```

</details>

<details open>
<summary><code>page_2.py</code></summary>

```python
import streamlit as st

st.markdown("# Page 2 ❄️")
st.sidebar.markdown("# Page 2 ❄️")
```

</details>

<details open>
<summary><code>page_3.py</code></summary>

```python
import streamlit as st

st.markdown("# Page 3 🎉")
st.sidebar.markdown("# Page 3 🎉")
```

</details>
<br />

Now run `streamlit run streamlit_app.py` and view your shiny new multipage app! The navigation menu will automatically appear, allowing users to switch between pages.

<Image alt="Switching between pages in a multipage Streamlit app" src="/images/mpa-v2-main-concepts.webp" />

Our documentation on [Multipage apps](/develop/concepts/multipage-apps) teaches you how to add pages to your app, including how to define pages, structure and run multipage apps, and navigate between pages. Once you understand the basics, [create your first multipage app](/get-started/tutorials/create-a-multipage-app)!

## AI agents

Streamlit is built for coding agents. It bundles official skills for AI coding agents, written by the team that builds Streamlit and matched to your installed version. Install them in your project so your agent follows current Streamlit APIs and best practices:

```bash
streamlit skills
```

Use `streamlit skills --global` to install them once for every project on your machine. For details, see [Build with coding agents](/develop/concepts/ai-agents/coding-agents).

Your apps can also serve AI agents. When you turn on the experimental agent API, agents can use your app as a tool over MCP, through the same logic as the browser and with no more access. For details, see [Agent-accessible apps](/develop/concepts/ai-agents/agent-access).

## Custom components

If you can't find the right component within the Streamlit library, try out custom components to extend Streamlit's built-in functionality. Explore and browse through popular, community-created components in the [Components gallery](https://streamlit.io/components). If you dabble in frontend development, you can build your own custom component with Streamlit's [components API](/develop/concepts/custom-components/components-v1/intro).

## Static file serving

As you learned in Streamlit fundamentals, Streamlit runs a server that clients connect to. That means viewers of your app don't have direct access to the files which are local to your app. Most of the time, this doesn't matter because Streamlt commands handle that for you. When you use `st.image(<path-to-image>)` your Streamlit server will access the file and handle the necessary hosting so your app viewers can see it. However, if you want a direct URL to an image or file you'll need to host it. This requires setting the correct configuration and placing your hosted files in a directory named `static`. For example, your project could look like:

```bash
your-project/
├── static/
│   └── my_hosted-image.png
└── streamlit_app.py
```

To learn more, read our guide on [Static file serving](/develop/concepts/configuration/serving-static-files).

## App testing

Good development hygiene includes testing your code. Automated testing allows you to write higher quality code, faster! Streamlit has a built-in testing framework that let's you build tests easily. Use your favorite testing framework to run your tests. We like [`pytest`](https://pypi.org/project/pytest/). When you test a Streamlit app, you simulate running the app, declare user input, and inspect the results. You can use GitHub workflows to automate your tests and get instant alerts about breaking changes. Learn more in our guide to [App testing](/develop/concepts/app-testing).
