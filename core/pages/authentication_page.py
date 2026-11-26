import json
import os

import streamlit as st

from core.scripts.utils import authenticate_id, TASK_INFO
from core.scripts import user_repository, database_repository

st.session_state.page = "authentication_page"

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
        prolific_id = st.text_input("Please input your name.", max_chars=200)

        consent_checkbox = st.checkbox("I consent to my annotations being compiled into datasets for open-source research. All annotations will be anonymized.")

        if prolific_id and consent_checkbox:
            user_repository.create_user(target_id, task=task, data={"prolific_id": "test " + prolific_id, "log": []})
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
# Welcome to the annotation demo

We usually use this website for crowdsourcing data from online platforms (like Prolific).

Users enter their ID, do a qualification test, do the study, and then receive a completion code which they can use for receiving compensation.

If a user fails the qualification test, they cannot continue and receive partial compensation. (We disabled that behavior for this exercise.)

Some side notes:

* When it asks for your Prolific ID, you can enter your name instead. 

* If you stay idle for a prolonged period of time, you may get logged out automatically. Progress is saved periodically, so getting logged out is no big deal.

* It will take approximately 45 minutes.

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