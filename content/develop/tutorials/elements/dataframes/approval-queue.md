---
title: Build an approval and bulk-review queue
slug: /develop/tutorials/elements/dataframe-approval-queue
description: Build an interactive approval and bulk-review queue in Streamlit using st.dataframe multi-row selections, ButtonColumn, side-drawer dialogs, fragments, SQLite audit writeback, and AppTest.
keywords: approval queue, bulk review, writeback, st.dataframe, on_select, ButtonColumn, st.dialog, side drawer, audit log, human in the loop, AppTest, workflow app
---

# Build an approval and bulk-review queue

Operational teams often need to review flagged items — such as high-value expense reports, AI-proposed price changes, or fraud alerts — approve safe records in bulk, inspect outliers in detail, and persist every decision with an audit trail.

In this tutorial, you'll build a runnable approval queue backed by a SQLite database (easily swapped for PostgreSQL or Snowflake with [`st.connection`](/develop/api-reference/connections/st.connection)) and verify the writeback flow with [`AppTest`](/develop/concepts/app-testing).

## Applied concepts

- Select multiple rows for bulk actions with [`st.dataframe`](/develop/api-reference/data/st.dataframe) (`on_select="rerun"`, `selection_mode="multi-row"`).
- Open a full-height right-hand detail drawer from each row with [`st.column_config.ButtonColumn`](/develop/api-reference/data/st.column_config/st.column_config.buttoncolumn) and [`@st.dialog(..., position="right")`](/develop/api-reference/execution-flow/st.dialog).
- Isolate queue reruns inside [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment) and stamp decisions with [`st.user`](/develop/api-reference/user/st.user).
- Write decisions transactionally to an append-only audit table and test the workflow headlessly with `AppTest`.

## Prerequisites

- This tutorial requires the following Python libraries:

  ```text
  streamlit>=1.68.0
  pandas
  ```

- You should have a clean working directory called `your-repository`.
- You should have a basic understanding of [Dataframes](/develop/concepts/design/dataframes) and [Edit and write back data](/develop/concepts/design/writeback).

## Summary

You'll build an expense approval queue for reports over $5,000 where reviewers can:

1. Filter pending expenses by risk level and minimum amount.
2. Select multiple rows with checkboxes and click **Approve selected** or **Reject selected** in a top action bar.
3. Click **Inspect** on any row to open a right-hand side drawer showing the full justification, policy check summary, and an individual approve/reject form requiring a comment for rejections.
4. Persist every decision transactionally into an append-only `decisions_audit` table stamped with the reviewer's email and UTC timestamp, then refresh only the queue fragment.
5. Verify the database writeback automatically using `pytest` and `AppTest`.

<Collapse title="Complete code" expanded={false}>

`app.py`:

```python
from datetime import datetime, timezone
import os
import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Expense approval queue", layout="wide")

DB_PATH = os.environ.get("APPROVAL_DB_PATH", "approvals.db")


def init_db(db_path: str) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                expense_id TEXT PRIMARY KEY,
                submitter TEXT NOT NULL,
                department TEXT NOT NULL,
                vendor TEXT NOT NULL,
                amount REAL NOT NULL,
                risk TEXT NOT NULL,
                justification TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS decisions_audit (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_id TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL,
                comment TEXT NOT NULL,
                reviewer TEXT NOT NULL,
                decided_at TEXT NOT NULL
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO expenses VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        "EXP-1001",
                        "A. Chen",
                        "Engineering",
                        "CloudCompute Inc.",
                        8_400.0,
                        "Low",
                        "Reserved GPU nodes for Q4 evaluation benchmarks.",
                    ),
                    (
                        "EXP-1002",
                        "M. Patel",
                        "Sales",
                        "Apex Summit Travel",
                        6_250.0,
                        "Medium",
                        "Three customer executive briefings in Chicago.",
                    ),
                    (
                        "EXP-1003",
                        "L. Gomez",
                        "Marketing",
                        "BrightWave Media",
                        14_900.0,
                        "High",
                        "Last-minute booth upgrade; vendor not on preferred list.",
                    ),
                    (
                        "EXP-1004",
                        "R. Kim",
                        "Operations",
                        "SecureSign Enterprise",
                        5_600.0,
                        "Low",
                        "Annual renewal for contract signing seats.",
                    ),
                ],
            )
        conn.commit()


def load_pending_expenses(db_path: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT expense_id, submitter, department, vendor, amount, risk, justification
            FROM expenses
            WHERE expense_id NOT IN (SELECT expense_id FROM decisions_audit)
            ORDER BY amount DESC
            """,
            conn,
        )


def load_audit_log(db_path: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT expense_id, status, reviewer, comment, decided_at
            FROM decisions_audit
            ORDER BY audit_id DESC
            """,
            conn,
        )


def record_decisions(
    db_path: str, expense_ids: list[str], status: str, comment: str, reviewer: str
) -> bool:
    decided_at = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(db_path) as conn:
        try:
            conn.executemany(
                """
                INSERT INTO decisions_audit (expense_id, status, comment, reviewer, decided_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                [(eid, status, comment, reviewer, decided_at) for eid in expense_ids],
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            conn.rollback()
            return False


init_db(DB_PATH)
EMPTY_SELECTION = {"selection": {"rows": [], "columns": [], "cells": []}}

# In production with st.login configured, gate access with:
# if not st.user.is_logged_in:
#     st.button("Log in to review", on_click=st.login)
#     st.stop()
reviewer_email = st.user.get("email") or "reviewer@example.com"


def bulk_decide(expense_ids: list[str], status: str, comment: str) -> None:
    saved = record_decisions(DB_PATH, expense_ids, status, comment, reviewer_email)
    # Assign an empty selection in a callback so the browser clears row checkboxes
    st.session_state["queue_table"] = EMPTY_SELECTION
    # Defer UI notices out of fragment callbacks; render them inside review_queue()
    if saved:
        st.session_state["_queue_notice"] = (
            "toast",
            f"{status} {len(expense_ids)} expense(s).",
        )
    else:
        st.session_state["_queue_notice"] = (
            "warning",
            "One or more selected expenses were already reviewed. The queue has been refreshed.",
        )


@st.dialog("Inspect expense", position="right", width="medium")
def inspect_expense(row: pd.Series) -> None:
    st.subheader(f"{row['expense_id']} — {row['vendor']}")
    with st.container(horizontal=True):
        st.metric("Amount", f"${row['amount']:,.2f}", border=True)
        st.metric("Risk tier", row["risk"], border=True)

    st.table(
        {
            "Submitter": row["submitter"],
            "Department": row["department"],
            "Policy check": "Requires VP sign-off" if row["amount"] >= 10_000 else "Standard manager review",
        },
        border="horizontal",
        width="content",
        alt="Expense submission metadata and policy check",
    )
    st.markdown(f"**Justification:** {row['justification']}")

    comment = st.text_area(
        "Reviewer comment",
        placeholder="Explain your decision (required when rejecting)",
        key=f"comment_{row['expense_id']}",
    )
    with st.container(horizontal=True):
        if st.button("Approve", type="primary", icon=":material/check:"):
            saved = record_decisions(
                DB_PATH,
                [row["expense_id"]],
                "Approved",
                comment.strip() or "Approved after inspection",
                reviewer_email,
            )
            st.session_state["queue_table"] = EMPTY_SELECTION
            st.session_state["_queue_notice"] = (
                ("toast", f"Approved {row['expense_id']}.")
                if saved
                else (
                    "warning",
                    f"{row['expense_id']} was already reviewed. The queue has been refreshed.",
                )
            )
            st.rerun()
        if st.button("Reject", icon=":material/close:"):
            if not comment.strip():
                st.error("Add a comment before rejecting an expense.")
            else:
                saved = record_decisions(
                    DB_PATH,
                    [row["expense_id"]],
                    "Rejected",
                    comment.strip(),
                    reviewer_email,
                )
                st.session_state["queue_table"] = EMPTY_SELECTION
                st.session_state["_queue_notice"] = (
                    ("toast", f"Rejected {row['expense_id']}.")
                    if saved
                    else (
                        "warning",
                        f"{row['expense_id']} was already reviewed. The queue has been refreshed.",
                    )
                )
                st.rerun()


st.title("Expense approval queue")
st.caption(f"Signed in as `{reviewer_email}`. Review expenses above $5,000.")


@st.fragment
def review_queue() -> None:
    if notice := st.session_state.pop("_queue_notice", None):
        level, message = notice
        if level == "toast":
            st.toast(message)
        else:
            st.warning(message)

    pending = load_pending_expenses(DB_PATH)
    audit = load_audit_log(DB_PATH)

    with st.container(horizontal=True, vertical_alignment="bottom"):
        risk_filter = st.pills(
            "Risk tier",
            ["Low", "Medium", "High"],
            selection_mode="multi",
            key="risk_filter",
        )
        min_amount = st.slider(
            "Minimum amount ($)",
            min_value=5_000,
            max_value=15_000,
            value=5_000,
            step=500,
            key="min_amount",
        )

    filtered = pending[pending["amount"] >= min_amount]
    if risk_filter:
        filtered = filtered[filtered["risk"].isin(risk_filter)]
    filtered = filtered.reset_index(drop=True)

    # Clear positional row selections whenever filters or underlying rows change
    row_ids = tuple(filtered["expense_id"])
    if st.session_state.get("_queue_row_ids") != row_ids:
        st.session_state["_queue_row_ids"] = row_ids
        st.session_state["queue_table"] = EMPTY_SELECTION

    if filtered.empty:
        st.info("No pending expenses match the current filters.")
    else:
        table_df = filtered[
            ["expense_id", "submitter", "department", "vendor", "amount", "risk"]
        ].assign(inspect=":material/open_in_new: Inspect")

        action_bar = st.container(horizontal=True, vertical_alignment="center")

        event = st.dataframe(
            table_df,
            on_select="rerun",
            selection_mode="multi-row",
            column_config={
                "expense_id": st.column_config.TextColumn("Expense ID", pinned=True),
                "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
                "inspect": st.column_config.ButtonColumn(
                    "", type="tertiary", key="inspect_click"
                ),
            },
            hide_index=True,
            key="queue_table",
            alt="Pending expense reports awaiting approval",
        )
        selected = filtered.iloc[[i for i in event.selection.rows if i < len(filtered)]]

        with action_bar:
            st.caption(f"{len(filtered)} pending · {len(selected)} selected")
            st.button(
                "Approve selected",
                type="primary",
                icon=":material/done_all:",
                disabled=selected.empty,
                key="approve_selected",
                on_click=bulk_decide,
                args=(selected["expense_id"].tolist(), "Approved", "Bulk approved"),
            )
            st.button(
                "Reject selected",
                icon=":material/block:",
                disabled=selected.empty,
                key="reject_selected",
                on_click=bulk_decide,
                args=(selected["expense_id"].tolist(), "Rejected", "Bulk rejected"),
            )

        if click := st.session_state.inspect_click:
            inspect_expense(filtered.iloc[click.row])

    with st.expander(f"Decision audit log ({len(audit)})"):
        st.dataframe(
            audit,
            hide_index=True,
            alt="Append-only log of recorded expense approval decisions",
        )


review_queue()
```

</Collapse>

## Build the example

### Step 1: Set up the database and append-only audit log

1. In `your-repository`, create `app.py` and add the database initialization and query helpers. Storing decisions in an append-only `decisions_audit` table keeps a full history of who approved or rejected each item and when.

   ```python
   from datetime import datetime, timezone
   import os
   import sqlite3
   import pandas as pd
   import streamlit as st

   st.set_page_config(page_title="Expense approval queue", layout="wide")

   DB_PATH = os.environ.get("APPROVAL_DB_PATH", "approvals.db")
   ```

   Reading `APPROVAL_DB_PATH` from the environment lets your automated tests point the app at a temporary SQLite file without touching local data.

2. Define `init_db`, `load_pending_expenses`, `load_audit_log`, and `record_decisions` (from the complete code above). Notice two key details:
   - `load_pending_expenses` excludes any `expense_id` already present in `decisions_audit`, so reviewed rows leave the queue automatically.
   - `decisions_audit.expense_id` is marked `UNIQUE`, and `record_decisions` uses parameterized `?` placeholders inside a single transaction (`conn.commit()`), catching `sqlite3.IntegrityError` and rolling back if another reviewer already decided one of the expenses.

   <Tip>

   When moving from SQLite to PostgreSQL or another SQLAlchemy database, use `conn = st.connection("sql")`, read with `conn.query(..., ttl=0)`, and write inside `with conn.session as session:`. For Snowflake, use `conn = st.connection("snowflake")` and write through `conn.cursor()` or a Snowpark `conn.session()`. See [PostgreSQL](/develop/tutorials/databases/postgresql) and [Snowflake](/develop/tutorials/databases/snowflake).

   </Tip>

### Step 2: Identify the signed-in reviewer

Read the reviewer's email from `st.user`. In production, configure OIDC authentication with [`st.login`](/develop/api-reference/user/st.login) and stop unauthenticated viewers before showing queue data:

```python
# In production with st.login configured, gate access with:
# if not st.user.is_logged_in:
#     st.button("Log in to review", on_click=st.login)
#     st.stop()
reviewer_email = st.user.get("email") or "reviewer@example.com"
```

### Step 3: Build the right-hand inspection drawer

Create an `@st.dialog` function with `position="right"` so reviewers can inspect a row's full metadata, justification, and policy rules without losing their place in the queue:

```python
@st.dialog("Inspect expense", position="right", width="medium")
def inspect_expense(row: pd.Series) -> None:
    st.subheader(f"{row['expense_id']} — {row['vendor']}")
    with st.container(horizontal=True):
        st.metric("Amount", f"${row['amount']:,.2f}", border=True)
        st.metric("Risk tier", row["risk"], border=True)

    st.table(
        {
            "Submitter": row["submitter"],
            "Department": row["department"],
            "Policy check": "Requires VP sign-off" if row["amount"] >= 10_000 else "Standard manager review",
        },
        border="horizontal",
        width="content",
        alt="Expense submission metadata and policy check",
    )
    st.markdown(f"**Justification:** {row['justification']}")

    comment = st.text_area(
        "Reviewer comment",
        placeholder="Explain your decision (required when rejecting)",
        key=f"comment_{row['expense_id']}",
    )
    with st.container(horizontal=True):
        if st.button("Approve", type="primary", icon=":material/check:"):
            saved = record_decisions(
                DB_PATH,
                [row["expense_id"]],
                "Approved",
                comment.strip() or "Approved after inspection",
                reviewer_email,
            )
            st.session_state["queue_table"] = EMPTY_SELECTION
            st.session_state["_queue_notice"] = (
                ("toast", f"Approved {row['expense_id']}.")
                if saved
                else (
                    "warning",
                    f"{row['expense_id']} was already reviewed. The queue has been refreshed.",
                )
            )
            st.rerun()
        if st.button("Reject", icon=":material/close:"):
            if not comment.strip():
                st.error("Add a comment before rejecting an expense.")
            else:
                saved = record_decisions(
                    DB_PATH,
                    [row["expense_id"]],
                    "Rejected",
                    comment.strip(),
                    reviewer_email,
                )
                st.session_state["queue_table"] = EMPTY_SELECTION
                st.session_state["_queue_notice"] = (
                    ("toast", f"Rejected {row['expense_id']}.")
                    if saved
                    else (
                        "warning",
                        f"{row['expense_id']} was already reviewed. The queue has been refreshed.",
                    )
                )
                st.rerun()
```

Notice that server-side Python validation checks `if not comment.strip():` before committing a rejection and shows an on-page `st.error` rather than relying on `st.toast` alone.

### Step 4: Combine multi-row selection, bulk actions, and `ButtonColumn` inside a fragment

Wrap the filter bar, action buttons, and table inside `@st.fragment` so filtering, selecting, and approving rows rerun only the queue:

- `on_select="rerun"` with `selection_mode="multi-row"` powers the **Approve selected** and **Reject selected** bulk actions.
- `st.column_config.ButtonColumn("", type="tertiary", key="inspect_click")` triggers the one-off row action to open `inspect_expense(filtered.iloc[click.row])`. Because a `ButtonColumn` click resets to `None` after its rerun, the drawer opens once per click and doesn't reopen on later interactions.
- Placing `action_bar = st.container(...)` before `st.dataframe` and writing the buttons into `with action_bar:` after reading `event.selection.rows` renders the action bar right above the table while keeping its disabled state in sync with the current selection.

Run your app with:

```bash
streamlit run app.py
```

### Step 5: Verify the writeback with `AppTest`

Create `test_app.py` next to `app.py` to verify that selecting a row and clicking **Approve selected** writes the expected record into `decisions_audit`:

```python
import sqlite3
from streamlit.testing.v1 import AppTest


def test_bulk_approve_writes_audit_record(tmp_path, monkeypatch):
    db_file = tmp_path / "test_approvals.db"
    monkeypatch.setenv("APPROVAL_DB_PATH", str(db_file))

    at = AppTest.from_file("app.py", default_timeout=10)
    at.user = {"is_logged_in": True, "email": "approver@example.com"}
    at.run()
    assert not at.exception

    # Select the first pending row and click "Approve selected"
    at.session_state["queue_table"] = {
        "selection": {"rows": [0], "columns": [], "cells": []}
    }
    at.run()
    at.button(key="approve_selected").click().run()
    assert not at.exception

    with sqlite3.connect(db_file) as conn:
        rows = conn.execute(
            "SELECT expense_id, status, reviewer FROM decisions_audit"
        ).fetchall()

    assert rows == [("EXP-1003", "Approved", "approver@example.com")]
```

Run the test suite with:

```bash
pytest test_app.py
```
