import streamlit as st
from numpy.random import default_rng as rng

df = rng(0).standard_normal((12, 2))

with st.card("Revenue", caption="Last 12 months"):
    st.line_chart(df)
