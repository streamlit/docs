import streamlit as st

with st.card("Accounts", caption="Needs review") as card:
    if card.header_extras.button("Refresh", icon=":material/refresh:"):
        st.toast("Refreshed")
    st.write("12 accounts need review.")
