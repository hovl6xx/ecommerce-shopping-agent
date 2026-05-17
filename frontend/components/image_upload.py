"""Image upload component — Phase 2."""
import streamlit as st
import base64


def render_image_upload():
    """Render image upload widget, return base64 string or None."""
    uploaded = st.file_uploader(
        "上传商品图片（可选）",
        type=["png", "jpg", "jpeg", "webp"],
        key="image_upload",
        label_visibility="collapsed",
    )
    if uploaded:
        image_bytes = uploaded.read()
        b64 = base64.b64encode(image_bytes).decode()
        st.image(image_bytes, caption="已上传图片", width=200)
        return b64
    return None
