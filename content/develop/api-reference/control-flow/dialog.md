---
title: st.dialog
slug: /develop/api-reference/execution-flow/st.dialog
description: st.dialog opens a multi-element modal overlay.
keywords: st.dialog, dialog, modal, overlay, popup, execution flow, control flow, experimental_dialog, multi-element
---

<Autofunction function="streamlit.dialog" oldName="streamlit.experimental_dialog" />

## Open a side drawer from a dataframe `ButtonColumn`

Pair a side drawer with [`st.column_config.ButtonColumn`](/develop/api-reference/data/st.column_config/st.column_config.buttoncolumn) to inspect or act on individual dataframe rows without leaving the table. Because a `ButtonColumn` click resets to `None` after its rerun, the drawer opens once per click and doesn't reopen on later interactions:

```python
import pandas as pd
import streamlit as st

orders = pd.DataFrame(
    {
        "order_id": ["ORD-401", "ORD-402", "ORD-403"],
        "customer": ["Northwind", "Contoso", "Fabrikam"],
        "amount": [12_400.0, 8_750.0, 21_300.0],
        "notes": [
            "Annual renewal approved by procurement.",
            "Expedited shipping requested for Q4 launch.",
            "Includes two onboarding workshops.",
        ],
        "details": [":material/open_in_new: Details"] * 3,
    }
)


@st.dialog("Order details", position="right")
def show_order(order):
    st.subheader(f"{order['order_id']} — {order['customer']}")
    st.metric("Amount", f"${order['amount']:,.2f}")
    st.markdown(order["notes"])


st.dataframe(
    orders[["order_id", "customer", "amount", "details"]],
    column_config={
        "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
        "details": st.column_config.ButtonColumn(
            "", type="tertiary", key="order_details_click"
        ),
    },
    hide_index=True,
    alt="Customer orders with row detail buttons",
)

if click := st.session_state.order_details_click:
    show_order(orders.iloc[click.row])
```

For a full approval workflow combining side drawers with database writeback, see [Build an approval and bulk-review queue](/develop/tutorials/elements/dataframe-approval-queue).

<GitHubIssuesHint label="feature:st.dialog" name="st.dialog" />
