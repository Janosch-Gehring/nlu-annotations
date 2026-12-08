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

overview, example_question = overview.split("##### **Question**: ", 1)
st.markdown(overview)
st.write("**Imagine you ask a chatbot the following question:**")
with st.chat_message("user"):
    st.write(example_question.strip())

left, right = st.columns(2)
for column, label, answer in ((left, "Answer 1", text_1), (right, "Answer 2", text_2)):
    with column:
        with st.chat_message("assistant"):
            st.write(f"**{label}**")
            st.markdown(answer.strip())

st.write("**Which answer would you prefer to get?**")
preference_left, preference_right = st.columns(2)
with preference_left:
    st.button("I like answer 1 more", disabled=True, use_container_width=True)
with preference_right:
    st.button("I like answer 2 more", disabled=True, use_container_width=True)
st.button("I don't like any answer more than the other", disabled=True, use_container_width=True)
st.text_input(
    "Is there anything you would like to explain about your choice?",
    placeholder="Type your answer here...",
    disabled=True,
    max_chars=200,
)
st.button("I want to skip this sample", disabled=True)

st.markdown("## The Annotation Procedure" + instructions)
