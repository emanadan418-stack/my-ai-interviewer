"""Small helpers shared by the app."""

import os

import streamlit as st
from dotenv import load_dotenv

from document_processor import extract_document, extract_multiple_documents  # noqa: F401

load_dotenv()


def get_key(name):
    # Find a key in .env or in Streamlit deployment secrets.
    value = os.getenv(name)
    if value:
        return value
    try:
        value = st.secrets[name]
    except Exception:
        value = None
    if not value:
        raise Exception(
            f"A required API key is missing. Open your .env file, add {name}, and restart the app."
        )
    return value


def read_resume(uploaded_file):
    # Accepts PDF, PPTX, or DOCX — delegates to document_processor.
    try:
        return extract_document(uploaded_file, max_chars=6000)
    except Exception as e:
        raise Exception(str(e))


def clean_one_line(text, max_length):
    # Remove line breaks and repeated spaces before untrusted text enters instructions.
    cleaned = " ".join(str(text).split())
    return cleaned[:max_length]
