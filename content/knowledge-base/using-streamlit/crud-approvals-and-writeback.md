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

## Next steps

- **Concise row-action and side-drawer pattern:** See [Dataframes — Row-level actions with `ButtonColumn` and side drawers](/develop/concepts/design/dataframes#row-level-actions-with-buttoncolumn-and-side-drawers).
- **SQL writeback architecture and validation:** See [Edit and write back data](/develop/concepts/design/writeback).
- **End-to-end runnable tutorial:** See [Build an approval and bulk-review queue](/develop/tutorials/elements/dataframe-approval-queue) for a complete SQLite-backed queue with uniqueness conflict handling and `AppTest` verification.
- **Database connections:** See the [PostgreSQL](/develop/tutorials/databases/postgresql) and [Snowflake](/develop/tutorials/databases/snowflake) tutorials.
