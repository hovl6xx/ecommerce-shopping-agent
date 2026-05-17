"""Chat UI rendering helpers."""
import streamlit as st


def render_chat_area():
    """Container helper — main logic is in app.py for state management."""
    pass


def render_message(role: str, content: str, products: list = None):
    """Render a single chat message with optional product cards."""
    with st.chat_message(role):
        st.markdown(content)


def render_user_message(content: str):
    with st.chat_message("user"):
        st.markdown(content)


def render_assistant_message(content: str, products: list = None):
    with st.chat_message("assistant"):
        st.markdown(content)
