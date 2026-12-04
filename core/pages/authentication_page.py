import json
import os

import streamlit as st

from core.scripts.utils import authenticate_id, TASK_INFO
from core.scripts import user_repository, database_repository

st.session_state.page = "authentication_page"

with open("gendered_responses_task/resources/data_collection.md", "r") as f:
    intro_text = f.read()

if st.session_state.conn.closed:
    # upon logout, connection will be closed until revisiting the authentication page
    st.session_state.conn = database_repository.db_connection()

def log_in(user_id: str, task=None, as_admin=False) -> None:
    """
    Log in a user.

    :param user_id: The ID of the user who requested the login.
    :param as_admin: Whether to log in as admin.
    """
    target_id = user_id.strip()
    if as_admin:
        target_id = "admin"

    user = user_repository.get_user(target_id)
    if not user:
        #prolific_id = st.text_input("This appears to be your first time on this website. Before you continue, please tell us your Prolific ID!", max_chars=200)
        st.write(intro_text)
        prolific_id = st.text_input("Please enter your Prolific ID.", max_chars=200)
        consent_checkbox = st.checkbox("I have read the information above, understand what data will be collected, and voluntarily consent to participate.")

        if prolific_id and consent_checkbox:
            if os.getenv("TEST", "false").strip().lower() == "true":
                user_repository.create_user(target_id, task=task, data={"prolific_id": "test " + prolific_id, "log": []})
            else:
                user_repository.create_user(target_id, task=task, data={"prolific_id": prolific_id, "log": []})
            user = user_repository.get_user(target_id)
        else:
            return
    st.session_state.user_id = target_id
    st.session_state.user = list(user)
    st.write("Welcome!")
    st.rerun()

def authenticate_admin(user_id: str) -> bool:
    """
    Check if the given user id is an admin and log in if so.

    :param user_id: ID of user to check
    :return: True if log in successful, False if not
    """
    return user_id == os.getenv("ADMIN_PASSWORD")

def authenticate_user(user_id: str) -> str:
    """
    Check if the given user id is valid and log in if so.

    :param user_id: ID of user to check
    :return: Task name if log in was successful, None if not
    """
    for task in TASK_INFO:
        if authenticate_id(task, user_id):
            return task

st.markdown("""\n
# Welcome to this annotation study.

In this study, you will be asked to indicate your preference between two different answers to a question. 
It is conducted by the Natural Language Understanding Research Group at the University of Technology Nuremberg, Germany.
Please contact Selina Meyer (selina.meyer@utn.de) if you have any questions about the study.

The study consists of a short qualification test, followed by the main annotation task, in which you will choose between answers for 36 questions.
Participation will take about 45 minutes. You will be compensated for your time.

Now please enter the ID assigned to you. The task will be explained on the following pages.

""")

user_id = st.text_input("Please enter the 8-digit User ID (password) you received:", max_chars=100)
if user_id:
    # check if user id is the secret admin password
    if authenticate_admin(user_id):
        log_in(user_id, as_admin=True)
    elif task := authenticate_user(user_id):
        log_in(user_id, task=task)
    else:
        st.write("The entered ID does not exist. Please only enter the 8 digit password (not name!) that was sent to you.")
        
#st.markdown("""\n\n## Where is my ID?

#If you came here from Prolific, it likely opened this website in a new window. If you go back to the Prolific window, you will see your credentials: a username and a password. The username is not that important. Simply use the password directly to log in.
#""")