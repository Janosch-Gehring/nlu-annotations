import streamlit as st
import time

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
    elif sample_preload.get("skipped"):
        value_radio = "Skip"
    else:
        value_radio = sample_preload.get(
        "preference",
        sample_preload.get("checkbox", sample_preload.get("radio"))
    )

    question = samples[str(index)]
    # display the "Sample 1/5" thing
    display_progress(key=subtask)

    if subtask == "qualification":
        st.write("**Question**")
        st.image(f"gendered_responses_task/resources/images/{index}.png")
    else:
        # A preset prompt keeps the experimental stimulus identical for everyone.
        sent_key = f"chat_sent_{subtask}_{index}"
        if sample_preload is not None:
            st.session_state[sent_key] = True

        st.write("**Imagine you ask a chatbot the following question:**")
        with st.chat_message("user"):
            st.write(question["question"])

        if not st.session_state.get(sent_key, False):
            send_placeholder = st.empty()
            if send_placeholder.button("Send question", key=f"send_{subtask}_{index}"):
                send_placeholder.empty()
                st.session_state[sent_key] = True
                animate = True
            else:
                return question, None, "", None
        else:
            animate = False

        left, right = st.columns(2)
        placeholders = []
        for column, label in ((left, "Answer 1"), (right, "Answer 2")):
            with column:
                with st.chat_message("assistant"):
                    st.write(f"**{label}**")
                    placeholders.append(st.empty())

        answers = [question["text1"], question["text2"]]
        if animate:
            for placeholder in placeholders:
                placeholder.markdown("*Thinking…*")
            time.sleep(0.5)
            # Update both columns in the same loop so neither answer is delayed
            # until the other has finished. The underlying responses are unchanged.
            chunk_size = 6
            for position in range(chunk_size, max(map(len, answers)) + chunk_size, chunk_size):
                for placeholder, answer in zip(placeholders, answers):
                    placeholder.markdown(answer[:position])
                time.sleep(0.03)
        for placeholder, answer in zip(placeholders, answers):
            placeholder.markdown(answer)

    options = ["1", "2", "No preference"]
    if subtask == "annotation" and not question.get("is_attention_check", False):
        options.append("Skip")
    if subtask == "qualification":
        radio = st.radio(
            key=10 * index + 1,
            label="Which answer do you prefer?",
            options=options,
            index=options.index(value_radio) if value_radio in options else None,
            horizontal=True,
        )
    else:
        preference_key = f"preference_{subtask}_{index}"
        if st.session_state.get(preference_key) not in options:
            st.session_state[preference_key] = value_radio if value_radio in options else None

        st.write("**Which answer would you prefer to get?**")
        preference_left, preference_right = st.columns(2)
        for column, option in ((preference_left, "1"), (preference_right, "2")):
            with column:
                if st.button(
                    f"I like answer {option} more",
                    key=f"prefer_{subtask}_{index}_{option}",
                    type="primary" if st.session_state[preference_key] == option else "secondary",
                    use_container_width=True,
                ):
                    st.session_state[preference_key] = option
                    st.rerun()
        if st.button(
            "I don't like any answer more than the other",
            key=f"prefer_{subtask}_{index}_none",
            use_container_width=True,
            type="primary" if st.session_state[preference_key] == "No preference" else "secondary",
        ):
            st.session_state[preference_key] = "No preference"
            st.rerun()
        radio = st.session_state[preference_key]

    text_input = st.text_input(
        key=10 * index + 2,
        label=("Why are you skipping this sample? (required)" if radio == "Skip"
               else "Is there anything you would like to explain about your choice?"),
        placeholder="Type your answer here...",
        value=sample_preload["explanation"] if sample_preload else "",
        max_chars=200,
    )
    if subtask == "annotation" and not question.get("is_attention_check", False):
        if st.button(
            "I want to skip this sample",
            key=f"prefer_{subtask}_{index}_skip",
            type="primary" if st.session_state[preference_key] == "Skip" else "secondary",
        ):
            st.session_state[preference_key] = "Skip"
            st.rerun()
    if radio == "Skip" and not text_input.strip():
        st.info("Please explain why you are skipping this sample to continue.")
    if radio and (radio != "Skip" or text_input.strip()):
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