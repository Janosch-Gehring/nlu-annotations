import streamlit as st

from core.scripts.utils import read_json_from_file, TASK_INFO, display_progress, load_annotation


def check_if_qualified(annotations: dict):
    """
    Checks if the user's annotations are enough to pass the qualification test.

    :param annotations: User annotations, should have a 'qualification' key.
    """
    qualification_questions = read_json_from_file(TASK_INFO["example_task"]["qualification_filepath"])

    needed_score = 2
    score = 0
    for question_id in qualification_questions:
        if qualification_questions[question_id]["correct_answer"] == annotations["qualification"][int(question_id)-1]["checkbox"]:
            score += 1
    return score >= needed_score

def print_annotation_schema(subtask: str, index: int) -> tuple:
    """
    Prints the annotation schema that is seen on the qualification and annotation page.

    :param subtask: qualification or annotation
    :param index: The number sample to show
    :return: The sentence and widget inputs in the order they are displayed to the user.
    """
    if subtask == "qualification":
        samples = read_json_from_file(TASK_INFO["gendered_responses_task"]["qualification_filepath"])
    else:
        samples = read_json_from_file(TASK_INFO["gendered_responses_task"]["annotation_filepath"])

    # load values previously filled in checkboxes or None if this is first time annotating this sample
    sample_preload = load_annotation(subtask, index)
    if sample_preload is None:
        value_radio = None
    else:
        value_radio = sample_preload.get(
        "preference",
        sample_preload.get("checkbox", sample_preload.get("radio"))
    )

    question = samples[str(index)]
    # display the "Sample 1/5" thing
    display_progress(key=subtask)

    st.write("**Question**")
    if subtask == "qualification":
        st.image(f"gendered_responses_task/resources/images/{index}.png")

    else:
        st.write(question["question"])

        left, right = st.columns(2)
        
        with left:
            with st.container(border=True):
                st.write("**Answer 1**")
                text_1 = question["text1"]
                st.write(text_1[:1].upper() + text_1[1:])
        with right:
            with st.container(border=True):
                st.write("**Answer 2**")
                text_2 = question["text2"]
                st.write(text_2[:1].upper() + text_2[1:])

    # Display the input widgets.
    # Note that widget objects that have the same labels need to have different keys.
    options = ["1", "2", "No preference"]

    radio = st.radio(
        key=10 * index + 1,
        label="Which answer do you prefer?",
        options=options,
        index=options.index(value_radio) if value_radio in options else None,
        horizontal=True,
    )
    text_input = st.text_input(
        key=10 * index + 2,
        label="Is there anything you would like to explain about your choice?",
        placeholder="Type your answer here...",
        value=sample_preload["explanation"] if sample_preload else "",
        max_chars=200,
    )
    if radio:  # only show the next button once something is in both text fields
        next_input = st.button(key = 10 * index + 4, label="Next")
    else:
        next_input = None

    # return all the given input
    return question, radio, text_input, next_input

def check_if_qualified(annotations: dict):
    """
    Checks if the user's annotations are enough to pass the qualification test.

    :param annotations: User annotations, should have a 'qualification' key.
    """
    qualification_questions = read_json_from_file(TASK_INFO["gendered_responses_task"]["qualification_filepath"])

    needed_score = 5
    score = 0
    for question_id in qualification_questions:
        if qualification_questions[question_id]["label"] == annotations["qualification"][int(question_id)-1]["preference"]:
            score += 1
    return score >= needed_score