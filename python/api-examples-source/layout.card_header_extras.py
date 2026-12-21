import streamlit as st
from numpy.random import default_rng as rng

df = rng(0).standard_normal((30, 1))

with st.card("Signups", caption="Per day") as card:
    extras = card.header_extras
    extras.badge("Live", color="green")
    period = extras.segmented_control(
        "Period",
        ["7 days", "30 days"],
        default="30 days",
        label_visibility="collapsed",
    )
    st.line_chart(df[:7] if period == "7 days" else df)
