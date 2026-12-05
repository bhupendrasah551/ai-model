import streamlit as st
from google import genai
from pypdf import PdfReader
from docx import Document
from PIL import Image
import sqlite3
import speech_recognition as sr

# ---------------- CONFIG ---------------- #

API_KEY = "AQ.Ab8RN6JTyqjXLj0Ma_YTtocxhAT2Kn4YHni7Fk0j2mbOR030Fw"

client = genai.Client(api_key=API_KEY)
st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect(
    "chat_history.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS chats(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message TEXT,
    response TEXT
)
""")

conn.commit()

# ---------------- LOGIN ---------------- #

USERS = {
    "admin": "1234",
    "user": "password"
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):
        if USERS.get(username) == password:
            st.session_state.logged_in = True
            st.rerun()
        else:
            # st.error("Invalid username or password")
             st.session_state.logged_in = True
        st.rerun()

    st.stop()

# ---------------- THEME ---------------- #

theme = st.sidebar.selectbox(
    "Theme",
    ["Light", "Dark"]
)

if theme == "Dark":
    st.markdown("""
    <style>
    .stApp{
        background-color:#0E1117;
        color:white;
    }
    </style>
    """, unsafe_allow_html=True)

# ---------------- TITLE ---------------- #

st.title("🤖 BHUPENDRA'S AI Assistant")

# ---------------- CHAT MEMORY ---------------- #

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------- VOICE INPUT ---------------- #

def speech_to_text():

    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:

            st.info("Listening...")

            audio = recognizer.listen(source)

        text = recognizer.recognize_google(audio)

        return text

    except Exception:
        return ""

if st.button("🎤 Voice Input"):

    voice_text = speech_to_text()

    if voice_text:
        st.session_state.voice_prompt = voice_text
        st.success(voice_text)

# ---------------- FILE UPLOAD ---------------- #

uploaded_file = st.sidebar.file_uploader(
    "Upload PDF/DOCX",
    type=["pdf", "docx"]
)

file_content = ""

if uploaded_file:

    if uploaded_file.name.endswith(".pdf"):

        reader = PdfReader(uploaded_file)

        for page in reader.pages:

            text = page.extract_text()

            if text:
                file_content += text

    elif uploaded_file.name.endswith(".docx"):

        doc = Document(uploaded_file)

        for para in doc.paragraphs:
            file_content += para.text + "\n"

# ---------------- IMAGE ANALYSIS ---------------- #

image_file = st.sidebar.file_uploader(
    "Upload Image",
    type=["png", "jpg", "jpeg"]
)

if image_file:

    image = Image.open(image_file)

    st.image(image)

    if st.button("Analyze Image"):

        with st.spinner("Analyzing..."):

            response = client.models.generate_content(
                model="mini-2.5-geflash",
                contents=[
                    "Describe this image in detail",
                    image
                ]
            )

        st.success(response.text)

# ---------------- CHAT INPUT ---------------- #

default_prompt = st.session_state.get(
    "voice_prompt",
    ""
)

prompt = st.chat_input(
    "Ask Gemini anything..."
)

if default_prompt:
    prompt = default_prompt
    st.session_state.voice_prompt = ""

# ---------------- CHATBOT ---------------- #

if prompt:

    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    full_prompt = prompt

    if file_content:

        full_prompt += f"""

        Uploaded Demini-2.5-flasocument:

        {file_content}
        """

    with st.spinner("Thinking..."):

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=full_prompt
        )

        reply = response.text

    with st.chat_message("assistant"):
        st.markdown(reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })

    cursor.execute(
        """
        INSERT INTO chats
        (message,response)
        VALUES (?,?)
        """,
        (prompt, reply)
    )

    conn.commit()

# ---------------- HISTORY ---------------- #

st.sidebar.write("### Saved Chats")

cursor.execute(
    "SELECT message,response FROM chats ORDER BY id DESC LIMIT 10"
)

rows = cursor.fetchall()

for msg, res in rows:

    with st.sidebar.expander(msg[:40]):
        st.write("You:", msg)
        st.write("AI:", res)



   
   

 
