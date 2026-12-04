import os
import streamlit as st

from core.scripts import user_repository, utils
from gendered_responses_task.common import utils as task_utils

if (
    os.getenv("TEST", "false").strip().lower() == "true"
    and user_repository.get_qualification() == 0
):
    utils.finish_qualification(lambda _: True)

# qualification progress dictates the current sample to show. Qualifications always need to have it
if "qualification_progress" not in st.session_state:
    st.session_state.qualification_progress = max(
        1,
        user_repository.get_checkpoint("qualification"),
    )
st.session_state.page = "gendered_responses_qualification_page_sample" + str(st.session_state.qualification_progress)

# user qualification of -1 or 1 mean that the test was already attempted
user_qualification = user_repository.get_qualification()
if user_qualification == 1 or user_qualification == 2:
    st.markdown("\n## You have successfully completed the qualification test. \n\n Select **Annotation** on the navigation bar to your left to start the main task.")
elif user_qualification == -1:
    st.markdown("\n## You have already attempted the qualification test. \n\n Unfortunately, you did not pass the qualification test. Contact us if you want to try again.\n\n" \
    "Copy the screenout code below and paste it into Prolific to receive your compensation. \n\n")
    st.code(os.environ["PROLIFIC_SCREENOUT_CODE"], language=None)

else:
    # get index of sample
    index = max(1, int(st.session_state.qualification_progress))
    st.session_state.qualification_progress = index

    back_button = None
    if index > 1:
        # Print a back button
        back_button = st.button(label="Back", key = 10 * index + 7)
    
    # print text and widgets
    question, radio, text_input, next_button = task_utils.print_annotation_schema("qualification", index)

    samples = utils.read_json_from_file(utils.TASK_INFO["gendered_responses_task"]["qualification_filepath"])
    annotation = {"question": question["question"], "preference": radio, "explanation": text_input, "answer_correct": samples[str(index)]["label"] == radio}

    if next_button:
        utils.handle_next_button(annotation, index, samples, "qualification", task_utils.check_if_qualified)

    if back_button:
        utils.handle_back_button(annotation, index, samples, "qualification")