import streamlit as st
from openai import OpenAI
import tempfile
import os

OPENAI_KEY = os.getenv("OPENAI_KEY")
WHITELIST = os.getenv("WHITELIST")
APP_PASSWORD = os.getenv("APP_PASSWORD")
MODEL = "whisper-1"

client = OpenAI(api_key=OPENAI_KEY)

def translate(audio_file):
    ext = "." + audio_file.name.split(".")[-1]

    # upload audio file to tmp file on disk
    with tempfile.NamedTemporaryFile(delete=True, suffix=ext) as tmp:
        tmp.write(audio_file.getvalue())
        # translate audio file
        with open(tmp.name, "rb") as file:
            result = client.audio.translations.create(
                model=MODEL,
                file=file
            )

            return result.text

def valid_user(un, pw):
    users = WHITELIST.split(",")
    return (un.lower() in users) and (pw == APP_PASSWORD)

def init_state():
    if "translation" not in st.session_state:
        st.session_state.translation = None
    if "audio_bytes" not in st.session_state:
        st.session_state.audio_bytes = None
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

def authorize_user():
    if not st.session_state.logged_in:
        with st.form("Login"):
            un = st.text_input("Enter Username")
            pw = st.text_input("Enter Password", type="password")
            login_submitted = st.form_submit_button("Login")
    
        if login_submitted:
            if valid_user(un, pw):
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Incorrect username or password")
        st.stop()  
    
def app():
    st.title("Translator")

    init_state()
    authorize_user()

    with st.form("upload_form"):
        audio_file = st.file_uploader("Upload audio", type=["m4a", "mp3", "wav"])
        submitted = st.form_submit_button("Translate")

    if submitted and audio_file is not None:
        st.session_state.audio_bytes = audio_file.getvalue()
        with st.spinner("Translating....", show_time=True):
            st.session_state.translation = translate(audio_file)

    if st.session_state.translation:
        st.audio(st.session_state.audio_bytes)
        st.text_area(label="Translation", value=st.session_state.translation, height="content")

        if st.button("reset"):
            st.session_state.translation = None
            st.session_state.audio_bytes = None
            st.rerun()

if __name__ == "__main__":
    app()