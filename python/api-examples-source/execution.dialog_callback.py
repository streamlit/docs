import streamlit as st

if "tasks" not in st.session_state:
    st.session_state.tasks = ["Write report", "Review PR"]

@st.dialog("Rename task")
def rename(index):
    name = st.text_input("Name", st.session_state.tasks[index])
    if st.button("Save"):
        st.session_state.tasks[index] = name
        st.rerun()

@st.fragment
def task_list():
    for index, task in enumerate(st.session_state.tasks):
        st.button(
            f"Rename {task}", key=f"task_{index}", on_click=rename, args=(index,)
        )

task_list()
