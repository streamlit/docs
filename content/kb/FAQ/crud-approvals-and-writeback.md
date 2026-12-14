---
title: Can I build CRUD apps, approval queues, and database writeback in Streamlit?
slug: /knowledge-base/using-streamlit/crud-approvals-and-writeback
description: Yes — build CRUD apps, approval queues, and audited database writeback in Streamlit using st.data_editor, column_config validation, st.dataframe multi-row selections, ButtonColumn, side-drawer dialogs, st.login, and transactional SQL writes.
keywords: CRUD, approval queue, database writeback, write back, st.data_editor, ButtonColumn, st.dialog, side drawer, audit log, PostgreSQL, Snowflake, st.login
---

# Can I build CRUD apps, approval queues, and database writeback in Streamlit?

**Yes.** Streamlit includes native primitives for spreadsheet-like editing, bulk review queues, row-level detail drawers, user identity, and transactional database writes — all inside one Python script so your UI, validation rules, and writeback logic stay in sync.

## Core building blocks

- **Inline CRUD editing and validation:** [`st.data_editor`](/develop/api-reference/data/st.data_editor) supports editing cells and adding or deleting rows (`num_rows="dynamic"`). Use [`st.column_config`](/develop/api-reference/data/st.column_config) (`required=True`, `min_value`, `max_value`, `validate`, `SelectboxColumn`) for fast client-side constraints, then re-validate business rules in Python before committing.
- **Bulk approvals:** [`st.dataframe(..., on_select="rerun", selection_mode="multi-row")`](/develop/api-reference/data/st.dataframe) lets reviewers check multiple rows and approve or reject them in one click.
- **Row-level inspection drawers:** Add [`st.column_config.ButtonColumn`](/develop/api-reference/data/st.column_config/st.column_config.buttoncolumn) to open a full-height [`@st.dialog(..., position="right")`](/develop/api-reference/execution-flow/st.dialog) side drawer for receipts, model reasoning, or comments.
- **Identity and transactional SQL writeback:** Authenticate reviewers with [`st.login`](/develop/api-reference/user/st.login), stamp audit records with [`st.user`](/develop/api-reference/user/st.user), and commit parameterized SQL writes via [`st.connection`](/develop/api-reference/connections/st.connection) — using `with conn.session as session:` for `SQLConnection` (PostgreSQL and other SQLAlchemy databases) or `conn.cursor()` / Snowpark `conn.session()` for `SnowflakeConnection`.

```python
import pandas as pd
import streamlit as st

queue = pd.DataFrame(
    {
        "item_id": ["PO-101", "PO-102"],
        "vendor": ["CloudHost", "DataTools"],
        "amount": [4_200.0, 9_800.0],
        "inspect": [":material/open_in_new: Inspect"] * 2,
    }
)


@st.dialog("Purchase order details", position="right")
def inspect_po(row: pd.Series) -> None:
    st.subheader(f"{row['item_id']} — {row['vendor']}")
    st.metric("Amount", f"${row['amount']:,.2f}")


event = st.dataframe(
    queue,
    on_select="rerun",
    selection_mode="multi-row",
    column_config={
        "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
        "inspect": st.column_config.ButtonColumn("", type="tertiary", key="po_inspect"),
    },
    hide_index=True,
    key="po_queue",
    alt="Purchase orders awaiting approval",
)

if st.button("Approve selected", type="primary", disabled=not event.selection.rows):
    st.toast(f"Approved {len(event.selection.rows)} purchase order(s).")

if click := st.session_state.po_inspect:
    inspect_po(queue.iloc[click.row])
```

To build a full SQL-backed queue with audit logging and automated `AppTest` checks, see [Build an approval and bulk-review queue](/develop/tutorials/elements/dataframe-approval-queue), [Edit and write back data](/develop/concepts/design/writeback), and the [PostgreSQL](/develop/tutorials/databases/postgresql) and [Snowflake](/develop/tutorials/databases/snowflake) tutorials.
