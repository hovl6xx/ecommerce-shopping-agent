"""SSE stream handler for Phase 2 streaming responses."""
import streamlit as st
from typing import Generator


def handle_stream(events: Generator[dict, None, None]):
    """Process SSE event stream and render progressively.

    Yields accumulated reply text and product list.
    """
    reply = ""
    products = []
    error = None

    placeholder = st.empty()

    for event in events:
        etype = event.get("type")

        if etype == "token":
            reply += event.get("content", "")
            placeholder.markdown(reply + "▌")

        elif etype == "products":
            products = event.get("content", [])

        elif etype == "done":
            placeholder.markdown(reply)
            break

        elif etype == "error":
            error = event.get("content", "Unknown error")
            placeholder.error(f"出错了: {error}")
            break

    return reply, products, error
