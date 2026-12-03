import streamlit as st

st.session_state.page = "gendered_responses_task_introduction_page"

with open("gendered_responses_task/resources/intro_text.md", "r") as f:
    intro_text = f.read()

if not st.session_state.user_id:
    st.markdown("""
Note: You are **not logged in** in this tab, so the qualification and annotation task do not show up in the sidebar.  

---
""")

overview, example = intro_text.split("##### Answer 1\n", 1)
text_1, example = example.split("##### Answer 2\n", 1)
text_2, instructions = example.split("Which answer do you prefer?", 1)
_, instructions = instructions.split("## The Annotation Procedure", 1)

st.markdown(overview)

left, right = st.columns(2)

with left:
    with st.container(border=True):
        st.markdown("##### Answer 1")
        st.markdown(text_1)

with right:
    with st.container(border=True):
        st.markdown("##### Answer 2")
        st.markdown(text_2)

st.radio(
    "Which answer do you prefer?",
    ["1", "2", "No preference"],
    horizontal=True,
    index=None,
    key="intro_example_preference",
)
st.text_input(
    "Please explain your choice in a few words.",
    placeholder="Type your answer here...",
    key="intro_example_explanation",
)

st.markdown("## The Annotation Procedure" + instructions)
