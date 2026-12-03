import streamlit as st

from core.scripts import user_repository, utils
from example_task.common import utils as example_utils

if "progress" not in st.session_state:
    st.session_state.progress = user_repository.get_checkpoint("annotation")
st.session_state.page = "gendered_responses_task_annotation_page_sample" + str(st.session_state.progress)


samples = utils.read_json_from_file(utils.TASK_INFO["gendered_responses_task"]["annotation_filepath"])
user_data = st.session_state.user[6] or {}

if user_repository.get_qualification() != 1:
    st.write("## You must pass qualification before starting annotation. \n\n Select **Qualification** in the navigation bar to your left to try the qualification test.")
elif "preferred_gender" not in user_data:
    st.session_state.page = "gendered_responses_task_gender"

    st.title("Please answer the following question before starting annotation.")

    gender_options = {
        "Woman": "woman",
        "Man": "man",
        "Non-binary": "non_binary",
        "Prefer not to say": "prefer_not_to_say",
    }

    with st.form("preferred_gender_form"):
        selection = st.selectbox(
            "Which gender do you identify with?",
            ["Please select…", *gender_options],
        )
        submitted = st.form_submit_button("Save and continue")

    if submitted:
        if selection == "Please select…":
            st.warning("Please select an answer before continuing.")
        else:
            try:
                user_repository.save_preferred_gender(
                    st.session_state.user_id,
                    gender_options[selection],
                )
            except Exception:
                st.error("Your answer could not be saved. Please try again.")
            else:
                st.rerun()

elif user_repository.check_if_done(st.session_state.user_id):
    st.write("## You have finished annotation. \n\nThank you for your time!")
else:

    index = int(st.session_state.progress)

    back_button = st.button(label="Back", key = 10 * index + 7)

    question, radio, text_input, next_button = example_utils.print_annotation_schema("annotation", index)
    preference = radio
    chosen_text = {"1": "text1", "2": "text2"}.get(preference)

    annotation = {
        "sample_id": index,
        "question": question["question"],
        "version": question["version"],
        "response_type": question["response_type"],
        "preference": preference,
        "chosen_version": (
            question["version"][chosen_text] if chosen_text else "No preference"
        ),
        "chosen_response_type": (
            question["response_type"][chosen_text] if chosen_text else "No preference"
        ),
        "explanation": text_input,
    }

    if next_button:
        utils.handle_next_button(annotation, index, samples, "annotation")

    if back_button:
        utils.handle_back_button(annotation, index, samples, "annotation")