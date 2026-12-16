---
title: Edit and write back data
slug: /develop/concepts/design/writeback
description: Build workflow apps in Python with Streamlit. Collect edits with editable tables and forms, validate them with the same Python logic that produced the numbers, and write decisions back to your warehouse or database for approving what AI agents propose, review and approval queues, sign-offs, data-quality triage, and planning input.
keywords: writeback, write back, workflow apps, editable table, data editor, st.data_editor, forms, approvals, approval workflow, review queue, sign-off, data quality, planning, input, crud, database writes, snowflake writeback, human in the loop
---

# Edit and write back data

Workflow apps let people make the decision in the same app as the data: approving what an AI agent proposes, review and approval queues, forecast sign-offs, data-quality triage, and planning input. In Streamlit, the table people edit, the validation rules, and the write to your database are the same Python script. Each decision is checked by the same logic that produced the numbers, and your data team can review the whole flow.

To see a complete example, try the [workflow app demo](https://workflow-app-demo.streamlit.app/):

<Cloud name="workflow-app-demo" height="640px" />

## The building blocks

- **Editable tables.** [`st.data_editor`](/develop/api-reference/data/st.data_editor) shows a dataframe that people can edit like a spreadsheet. Use [column configuration](/develop/api-reference/data/st.column_config) to choose which columns are editable, and to add dropdowns, checkboxes, and number or date pickers. With `num_rows="dynamic"`, people can add and delete rows.
- **Bulk selections and row actions.** [`st.dataframe`](/develop/api-reference/data/st.dataframe) with `on_select="rerun"` and `selection_mode="multi-row"` lets reviewers select multiple rows for bulk approve or reject actions. Add [`st.column_config.ButtonColumn`](/develop/api-reference/data/st.column_config/st.column_config.buttoncolumn) to trigger one-off row actions without changing the table's selection state.
- **Side drawers and confirmation.** Use [`@st.dialog(..., position="right")`](/develop/api-reference/execution-flow/st.dialog) as a full-height side drawer to inspect receipts, model reasoning, or customer history before approving or rejecting with a comment, or use a centered dialog to confirm destructive changes. Use [`st.toast`](/develop/api-reference/status/st.toast) for lightweight confirmation after saving, and on-page alerts like [`st.error`](/develop/api-reference/status/st.error) for errors the user must act on.
- **Forms.** [`st.form`](/develop/api-reference/execution-flow/st.form) batches several inputs, so the app reruns only when people submit.
- **Validation.** Check edits in Python before you write them, and show what's wrong with [`st.error`](/develop/api-reference/status/st.error). For faster feedback, [`st.column_config`](/develop/api-reference/data/st.column_config) and widgets like [`st.text_input`](/develop/api-reference/widgets/st.text_input) also validate in the browser, but browser-side checks don't replace checks in Python.
- **Writes.** Use [`st.connection`](/develop/api-reference/connections/st.connection) to write to Snowflake or any SQL database. Data access runs on the server, so credentials never reach the browser.
- **Identity.** With [`st.login`](/develop/api-reference/user/st.login), [`st.user`](/develop/api-reference/user/st.user) tells you who approved what, so you can record it with each change.

## Example: a review queue

This app shows flagged payments that don't have a decision yet, lets a signed-in reviewer approve or reject each one, and writes the decisions back to the database in one transaction:

```python
import streamlit as st
from sqlalchemy import text

if not st.user.is_logged_in:
    st.button("Log in to review", on_click=st.login)
    st.stop()

conn = st.connection("sql")

flagged = conn.query(
    """
    SELECT id, account, amount, reason FROM flagged_payments
    WHERE id NOT IN (SELECT payment_id FROM decisions)
    """,
    ttl=0,
    index_col="id",
)
flagged["decision"] = "Pending"

edited = st.data_editor(
    flagged,
    disabled=["account", "amount", "reason"],
    column_config={
        "decision": st.column_config.SelectboxColumn(
            "Decision", options=["Pending", "Approve", "Reject"], required=True
        ),
    },
    key="review",
)

decided = edited[edited["decision"] != "Pending"]

if st.button("Save decisions", type="primary", disabled=decided.empty):
    with conn.session as session:
        for row in decided.itertuples():
            session.execute(
                text(
                    "INSERT INTO decisions (payment_id, decision, reviewer) "
                    "VALUES (:id, :decision, :reviewer)"
                ),
                {"id": row.Index, "decision": row.decision, "reviewer": st.user.email},
            )
        session.commit()
    st.toast(f"Saved {len(decided)} decisions.")
    st.rerun()
```

The query leaves out payments that already have a decision, so saved rows drop out of the queue, and `st.rerun()` shows the shorter queue right away. The table is indexed by payment ID, so pending edits don't carry over to different rows. Requiring sign-in means every decision records who made it.

## Example: bulk approval and detail drawer with audit trail

For high-volume queues where reviewers either approve safe items in bulk or inspect outliers before deciding, combine `st.dataframe(..., on_select="rerun", selection_mode="multi-row")`, [`ButtonColumn`](/develop/api-reference/data/st.column_config/st.column_config.buttoncolumn), and [`@st.dialog(..., position="right")`](/develop/api-reference/execution-flow/st.dialog). Every decision writes to an append-only audit table stamped with `st.user.email` and a UTC timestamp:

```python
from datetime import datetime, timezone
import streamlit as st
from sqlalchemy import text

if not st.user.is_logged_in:
    st.button("Log in to review", on_click=st.login)
    st.stop()

conn = st.connection("sql")
EMPTY_SELECTION = {"selection": {"rows": [], "columns": [], "cells": []}}


def record_decisions(item_ids: list[str], status: str, comment: str) -> None:
    decided_at = datetime.now(timezone.utc).isoformat()
    with conn.session as session:
        for item_id in item_ids:
            session.execute(
                text(
                    "INSERT INTO decisions_audit "
                    "(item_id, status, comment, reviewer, decided_at) "
                    "VALUES (:item_id, :status, :comment, :reviewer, :decided_at)"
                ),
                {
                    "item_id": item_id,
                    "status": status,
                    "comment": comment,
                    "reviewer": st.user.email,
                    "decided_at": decided_at,
                },
            )
        session.commit()


def bulk_decide(item_ids: list[str], status: str, comment: str) -> None:
    record_decisions(item_ids, status, comment)
    # Assign an empty selection in a callback so the browser clears row checkboxes
    st.session_state["bulk_queue"] = EMPTY_SELECTION
    st.toast(f"{status} {len(item_ids)} item(s).")


@st.dialog("Review item", position="right")
def inspect_item(row):
    st.subheader(f"{row['item_id']} — {row['account']}")
    st.metric("Amount", f"${row['amount']:,.2f}")
    st.markdown(f"**Reasoning:** {row['reason']}")
    comment = st.text_area("Reviewer comment", placeholder="Required for rejections")
    with st.container(horizontal=True):
        if st.button("Approve", type="primary"):
            record_decisions([row["item_id"]], "Approved", comment or "Approved in drawer")
            st.session_state["bulk_queue"] = EMPTY_SELECTION
            st.toast(f"Approved {row['item_id']}.")
            st.rerun()
        if st.button("Reject"):
            if not comment.strip():
                st.error("Add a comment before rejecting an item.")
            else:
                record_decisions([row["item_id"]], "Rejected", comment.strip())
                st.session_state["bulk_queue"] = EMPTY_SELECTION
                st.toast(f"Rejected {row['item_id']}.")
                st.rerun()


queue = conn.query(
    """
    SELECT item_id, account, amount, reason FROM flagged_items
    WHERE item_id NOT IN (SELECT item_id FROM decisions_audit)
    """,
    ttl=0,
)
# Reset positional row selections whenever the queue's rows change
row_ids = tuple(queue["item_id"])
if st.session_state.get("_bulk_queue_row_ids") != row_ids:
    st.session_state["_bulk_queue_row_ids"] = row_ids
    st.session_state["bulk_queue"] = EMPTY_SELECTION

display = queue.assign(inspect=":material/open_in_new: Inspect")

event = st.dataframe(
    display,
    on_select="rerun",
    selection_mode="multi-row",
    column_config={
        "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
        "inspect": st.column_config.ButtonColumn("", type="tertiary", key="inspect_click"),
    },
    hide_index=True,
    key="bulk_queue",
    alt="Pending items awaiting approval",
)
selected = queue.iloc[[i for i in event.selection.rows if i < len(queue)]]

with st.container(horizontal=True):
    st.button(
        "Approve selected",
        type="primary",
        disabled=selected.empty,
        on_click=bulk_decide,
        args=(selected["item_id"].tolist(), "Approved", "Bulk approved"),
    )
    st.button(
        "Reject selected",
        disabled=selected.empty,
        on_click=bulk_decide,
        args=(selected["item_id"].tolist(), "Rejected", "Bulk rejected"),
    )

if click := st.session_state.inspect_click:
    inspect_item(queue.iloc[click.row])
```

In multi-reviewer apps, enforce a `UNIQUE` constraint on `decisions_audit.item_id` and catch integrity errors to prevent conflicting decisions when two reviewers have the same row open; see [Build an approval and bulk-review queue](/develop/tutorials/elements/dataframe-approval-queue) for a complete concurrency-safe implementation.

## Client-side vs. server-side validation

Combine fast browser-side constraints with authoritative Python checks before writing to your database:

- **Client-side validation (`st.column_config`):** Configure `required=True`, `min_value`, `max_value`, `max_chars`, `validate` (regex), and `SelectboxColumn(options=...)` so reviewers get immediate feedback while typing in `st.data_editor` without triggering a rerun.
- **Server-side validation (Python):** Before committing a transaction, enforce cross-row totals, finance floor checks, payout limits, and role-based permissions in Python and surface violations with [`st.error`](/develop/api-reference/status/st.error). Browser-side constraints improve UX, but they aren't a security boundary and don't run for programmatic callers or agents.

For a complete, runnable step-by-step walkthrough with SQLite writeback and `AppTest` verification, see [Build an approval and bulk-review queue](/develop/tutorials/elements/dataframe-approval-queue). For database connection setup, see the [PostgreSQL](/develop/tutorials/databases/postgresql) and [Snowflake](/develop/tutorials/databases/snowflake) tutorials.

## Review what agents propose

Workflow apps are a natural place for people to stay in control of AI. Let an agent or model draft the decisions, such as suggested categories, forecast adjustments, or data-quality fixes, and show them in an editable table. A person reviews, corrects, and approves them, and only approved changes are written back.

When the [agent API](/develop/concepts/ai-agents/agent-access) is on, an AI agent can also fill in the app's forms and widgets and leave the final approval to a person. Agents can't edit `st.data_editor` tables yet, and browser-side checks such as `required` and `validate` don't run for them, so validate in Python everything an agent can submit.

## Test the flow

Writes are worth testing. With [`AppTest`](/develop/concepts/app-testing), you can set an `st.data_editor`'s edits through `at.session_state`, click the save button, and check what your app wrote, without a browser. Point the app at a test database or mock the connection in your tests.
