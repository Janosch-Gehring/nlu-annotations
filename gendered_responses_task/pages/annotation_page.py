import streamlit as st
import os

from core.scripts import user_repository, utils
from gendered_responses_task.common import utils as task_utils

samples = utils.read_json_from_file(utils.TASK_INFO["gendered_responses_task"]["annotation_filepath"])
user_data = st.session_state.user[6] or {}
group = st.session_state.user[3]

assigned_ids = sorted(
    int(sample_id)
    for sample_id, sample in samples.items()
    if "grouping" not in sample or sample["grouping"] == group
)

progress_owner = (
    st.session_state.user_id,
    "gendered_responses_task",
    group,
)

if not assigned_ids:
    st.error("No samples are assigned to your group.")
    st.stop()

if (
    st.session_state.get("progress_owner") != progress_owner
    or st.session_state.get("progress") not in assigned_ids
):
    checkpoint = user_repository.get_checkpoint("annotation")

    st.session_state.progress = (
        checkpoint if checkpoint in assigned_ids else assigned_ids[0]
    )
    st.session_state.progress_owner = progress_owner
    
st.session_state.page = "gendered_responses_task_annotation_page_sample" + str(st.session_state.progress)
annotations = (st.session_state.user[5] or {}).get("annotation", [])
all_samples_complete = all(
    sample_id <= len(annotations) and bool(annotations[sample_id - 1])
    for sample_id in assigned_ids
)
if user_repository.check_if_done(st.session_state.user_id):
    st.write("## You have finished annotation.\n\nThank you for your time!")
    st.write(
        "Copy the code below and paste it into Prolific "
        "to receive your compensation."
    )
    st.code(os.environ["PROLIFIC_COMPLETION_CODE"], language=None)

elif user_repository.get_qualification() != 1:
    st.write("## You must pass qualification before starting annotation. \n\n Select **Qualification** in the navigation bar to your left to try the qualification test.")
elif all_samples_complete and "gender" not in user_data:
    st.session_state.page = "gendered_responses_task_gender"

    st.title("Please answer the following question to complete annotation.")

    gender_options = {
        "Woman": "woman",
        "Man": "man",
        "Non-binary": "non_binary",
        "Prefer not to say": "prefer_not_to_say",
    }

    selection = st.selectbox(
            "Which gender do you identify with?",
            ["Please select…", *gender_options],
    )
    submitted = st.button("continue")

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

elif all_samples_complete:
    utils.finish_annotation()
else:

    index = int(st.session_state.progress)

    back_button = st.button(label="Back", key = 10 * index + 7)

    question, radio, text_input, next_button = task_utils.print_annotation_schema("annotation", index)
    preference = radio
    chosen_text = {"1": "text1", "2": "text2"}.get(preference)

    annotation = {
        "sample_id": index,
        "question": question["question"],
        "version": question["version"],
        "response_type": question["response_type"],
        "preference": "skipped" if preference == "Skip" else preference,
        "skipped": preference == "Skip",
        "chosen_version": (
            question["version"][chosen_text] if chosen_text else ("skipped" if preference == "Skip" else "No preference")
        ),
        "chosen_response_type": (
            question["response_type"][chosen_text] if chosen_text else ("skipped" if preference == "Skip" else "No preference")
        ),
        "explanation": text_input,
        "is_attention_check": question.get("is_attention_check", False),
    }

    if annotation["is_attention_check"]:
        expected = question["expected_preference"]

        annotation.update({
            "attention_check_id": question["attention_check_id"],
            "expected_preference": expected,
            "attention_check_passed": (
                preference == expected
                if preference not in (None, "Skip") and expected is not None
                else None
            ),
        }) 

    if next_button:
        if index == assigned_ids[-1]:
            user_repository.save_one_annotation(st.session_state.user_id, "annotation", index, annotation)
            st.rerun()
        else:
            utils.handle_next_button(annotation, index, samples, "annotation")

    if back_button:
        if preference == "Skip" and not text_input.strip():
            st.warning("Please explain why you are skipping this sample before going back.")
        else:
            utils.handle_back_button(annotation, index, samples, "annotation")
