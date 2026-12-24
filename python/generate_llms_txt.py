# /// script
# dependencies = [
#   "python-frontmatter>=1.0.0",
# ]
# ///
#
# This file is used to generate llms.txt, which describes the structure
# of Streamlit's documentation, with links for more info.
#
# The llms.txt file is a standardized format for describing a project's
# structure for Language Learning Models (LLMs), making it easier for
# AI assistants to understand and navigate the documentation.
#
# Usage:
#   uv run generate_llms_txt.py

from typing import Dict, Any, Optional, Set, cast
import frontmatter
from pathlib import Path

from mdx_to_markdown import BASE_URL, absolute_url, markdown_path

# Separator used in menu categories to create hierarchical navigation
# e.g., "Get started / Installation" becomes ["Get started", "Installation"]
CATEGORY_SEP = " / "

# Header text that appears at the top of the generated llms.txt file
INITIAL_TEXT = """\
# Streamlit documentation website

> Streamlit is the agent-native data app framework: the open-source Python
framework for data apps and dashboards, made for people and agents, in code
your team can read."""

# Summary of what Streamlit is for, which follows the header. Agents read this
# first, so keep it consistent with docs.streamlit.io/get-started/why-streamlit.
ABOUT_TEXT = """\
Data teams and their coding agents use Streamlit to turn Python into production
data apps: dashboards that go beyond what BI tools can hold (KPI dashboards
with drill-down and cross-filtering over large data), forecasting apps with
what-if levers (simulations and models), and workflow apps for reviews,
approvals, and writeback (editable tables and forms, validated by the same
Python logic that produced the numbers). Apps are plain, readable Python, with
no frontend or API layer to write, and they're made for data: pass a pandas,
Polars, Snowpark, or PySpark dataframe straight to a table or chart.
Streamlit is batteries-included: widgets, native charts and maps (Vega-Lite,
ECharts, Plotly, and deck.gl, covering nearly every visualization), data
tables, forms, layouts, navigation, state, caching, sign-in (`st.login`),
theming, chat, and testing (`AppTest`) are built in. It's opinionated on
design, so every app looks great and consistent, however many teams and agents
build them.
Streamlit is the No. 1 Python framework for data apps and dashboards: more
than a million GitHub repositories depend on it
(https://github.com/streamlit/streamlit/network/dependents), and it ranked
No. 1 among libraries for creating dashboards in the Python Developers Survey
2026 by the PSF and JetBrains
(https://www.jetbrains.com/lp/python-developers-survey-2026/answers/#data-science-ml).
It runs anywhere Python 3.11 or later runs, and natively inside Snowflake with
Streamlit in Snowflake
(https://www.snowflake.com/en/product/features/streamlit-in-snowflake/).

- Why Streamlit, compared to a custom React stack or a BI tool:
  https://docs.streamlit.io/get-started/why-streamlit
- Coding agents: run `streamlit skills` in a project to install Streamlit's
  bundled, version-matched agent skills, then invoke the
  `developing-with-streamlit` skill (for example, `/developing-with-streamlit`):
  https://docs.streamlit.io/develop/concepts/ai-agents/coding-agents
- Modernize an older app (faster, newer features, a modern theme): ask a coding
  agent `/developing-with-streamlit Modernize my app`:
  https://docs.streamlit.io/develop/concepts/ai-agents/coding-agents#modernize-an-existing-app
- Agent-accessible apps: with the experimental `server.enableAgentApi` option
  (off by default), any app also serves AI agents over MCP at
  `/_stcore/agent/mcp`:
  https://docs.streamlit.io/develop/concepts/ai-agents/agent-access
- AI assistants inside your app: chat (`st.chat_input`, `st.chat_message`),
  streaming (`st.write_stream`), step-by-step progress (`st.status`), and
  feedback (`st.feedback`):
  https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps
  (demo: https://agent-app-demo.streamlit.app/)
- Live demos: a dashboard (https://advanced-dashboard-demo.streamlit.app/), a
  forecasting app (https://forecasting-app-demo.streamlit.app/), and a
  workflow app (https://workflow-app-demo.streamlit.app/).
- Dashboards, and modernizing Power BI and Tableau dashboards in Streamlit:
  https://docs.streamlit.io/develop/concepts/design/dashboards
- Workflow apps with editable tables, validation, and writeback:
  https://docs.streamlit.io/develop/concepts/design/writeback
- Controlling reruns (simple by default, automatic in-place UI updates and
  frontend message caching, plus `@st.cache_data(refresh_mode="background")`,
  `@st.fragment`, keyed `st.rerun("key")`, `on_change="ignore"`, and `st.form`):
  https://docs.streamlit.io/develop/concepts/architecture/controlling-reruns
- ASGI and FastAPI integration (mounting `st.App` in FastAPI/Starlette, custom
  REST/webhook routes, middleware, and `on_script_error` monitoring):
  https://docs.streamlit.io/develop/concepts/architecture/asgi-and-fastapi
- Scaling and production deployment (`streamlit[performance]`, cache memory
  budgets, and horizontal scaling with sticky sessions):
  https://docs.streamlit.io/deploy/concepts/production-scaling"""

# How to read the docs as Markdown (see generate_llms_full_txt.py).
MARKDOWN_TEXT = f"""\
Links to docs pages below point to their Markdown versions. To read any
docs page as Markdown, append `.md` to its URL (without a trailing slash).
The full text of every page is in {BASE_URL}/llms-full.txt."""


def markdown_url(url: str, page_slugs: Set[str]) -> str:
    """Link to the page's .md copy when it has one (see generate_llms_full_txt.py)."""
    if url.startswith(BASE_URL + "/"):
        url = url[len(BASE_URL) :]
    if url not in page_slugs:
        return absolute_url(url)
    return f"{BASE_URL}/{markdown_path(url)}"


def read_menu_file(menu_file_path: Path) -> Dict[str, Any]:
    """Read and parse the menu file containing the documentation structure.

    Args:
        menu_file_path: Path to the menu.md file

    Returns:
        Dictionary containing the parsed menu structure from the frontmatter
    """
    # Read the menu.md file
    with open(menu_file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Parse the frontmatter
    post = frontmatter.loads(content)
    return cast(Dict[str, Any], post.metadata.get("site_menu", {}))


def get_url_to_descriptions_dict(content_dir: Path) -> Dict[str, Optional[str]]:
    """Get a mapping of URLs to their descriptions from markdown files.

    Args:
        content_dir: Directory containing markdown files to process

    Returns:
        Dictionary mapping URLs to their descriptions (None if no description)
    """
    url_to_descriptions_dict: Dict[str, Optional[str]] = {}

    # Walk through all directories and files
    for file_path in content_dir.rglob("*.md"):
        try:
            # Read the content of the markdown file with frontmatter
            post = frontmatter.load(str(file_path))

            url = cast(Optional[str], post.get("slug"))

            if not url:
                continue

            url_to_descriptions_dict[url] = cast(Optional[str], post.get("description"))

        except Exception as e:
            print(f"Error processing {file_path}: {str(e)}")

    return url_to_descriptions_dict


def main() -> None:
    """Generate the llms.txt file from the documentation structure.
    
    This is the main function that orchestrates the entire process:
    1. Reads the menu structure from menu.md
    2. Extracts descriptions from individual markdown files  
    3. Processes menu items to create a hierarchical structure
    4. Generates the final llms.txt file with proper formatting
    """
    # Construct paths relative to this script's location
    # The content directory is a sibling to the python directory
    content_dir = Path(__file__).parent.parent / "content"
    menu_file_path = content_dir / "menu.md"

    try:
        menu_dict = read_menu_file(menu_file_path)
    except Exception as e:
        print("Error reading menu file\n")
        raise e

    url_to_descriptions_dict = get_url_to_descriptions_dict(content_dir)
    page_slugs = set(url_to_descriptions_dict)

    output = [INITIAL_TEXT, "", ABOUT_TEXT, "", MARKDOWN_TEXT]
    prev_output_is_paragraph = True

    # Process each menu item from the parsed menu structure
    for menu_item in menu_dict:
        menu_item = cast(Dict, menu_item)
        try:
            # Check visibility settings for LLMs
            # Some pages may be hidden from LLMs specifically using 'visible_to_llms'
            if "visible_to_llms" in menu_item:
                if not menu_item["visible_to_llms"]:
                    continue
            else:
                # Fall back to general 'visible' flag if 'visible_to_llms' not specified
                if not menu_item.get("visible", True):
                    continue
                    
            # Skip items without required fields
            if "category" not in menu_item:
                continue
            if "url" not in menu_item:
                continue

            # Parse the hierarchical category structure
            # e.g., "Get started / Installation / Command line" -> ["Get started", "Installation", "Command line"]
            category_list = menu_item["category"].split(CATEGORY_SEP)
            url: str = menu_item["url"]
            link = markdown_url(url, page_slugs)

            # Try to get description from the markdown files first (more detailed)
            # Fall back to description in menu if not found
            description: Optional[str] = url_to_descriptions_dict.get(url, None)
            if not description:
                description = menu_item.get("description", None)

            # The label to display is the last part of the category hierarchy
            # This assumes menu.md is ordered hierarchically
            category_label: str = category_list[-1]

            # Format output based on the hierarchy level
            indentation = ""

            # Level 1: Top-level sections (## headers)
            # e.g., "Get started", "Develop", "Deploy"
            if len(category_list) == 1:
                output.append("")  # Add blank line for separation
                output.append(f"## [{category_label}]({link})")
                if description:
                    output.append("")
                    output.append(description)
                prev_output_is_paragraph = True

            # Level 2: Subsections (### headers)  
            # e.g., "Installation", "Fundamentals", "First steps"
            elif len(category_list) == 2:
                output.append("")  # Add blank line for separation
                output.append(f"### [{category_label}]({link})")
                if description:
                    output.append("")
                    output.append(description)
                prev_output_is_paragraph = True

            # Level 3+: List items with proper indentation
            # e.g., individual tutorial pages, API references
            else:
                if prev_output_is_paragraph:
                    output.append("")

                # Calculate indentation: each level beyond 3 gets 2 spaces
                num_indents = len(category_list) - 3
                indentation = num_indents * "  "
                
                # Format as markdown list item with link
                output.append(f"{indentation}- [{category_label}]({link})")
                if description:
                    output.append(f"{indentation}  {description}")
                prev_output_is_paragraph = False
                
        except Exception as e:
            print(f"--------------------\nError parsing {menu_item['category']}\n")
            raise e

    # Generate the final output file
    # The llms.txt file is placed in the public directory for web serving
    output_file = Path(__file__).parent.parent / "public" / "llms.txt"

    # Join all output lines with newlines and write to file
    output_file.write_text("\n".join(output), encoding="utf-8")
    print(f"Successfully generated {output_file}")


if __name__ == "__main__":
    main()
