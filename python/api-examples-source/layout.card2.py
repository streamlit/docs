import streamlit as st
from numpy.random import default_rng as rng

df = rng(0).standard_normal((30, 1))

left, right = st.columns(2)
with left.card("Signups", caption="Per day"):
    st.bar_chart(df)
with right.card("Churn", caption="Per day"):
    st.write("Churn is flat this month.")
