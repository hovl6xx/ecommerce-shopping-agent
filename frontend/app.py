"""Streamlit frontend — Smart Shopping Agent with streaming and image upload."""
import uuid
import streamlit as st
from components.chat_ui import render_message
from components.sidebar import render_sidebar
from components.product_card import render_product_card
from components.image_upload import render_image_upload
from utils.api_client import APIClient

st.set_page_config(
    page_title="智能导购助手",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state init ────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "streaming" not in st.session_state:
    st.session_state.streaming = True

api = APIClient()

# ── Sidebar ───────────────────────────────────────────────────────
render_sidebar(api)

# ── Main title ────────────────────────────────────────────────────
st.title("🛍️ 智能导购助手")
st.caption("基于 AI 的多模态电商导购 — 支持文字、图片输入，流式对话体验")

# ── Chat area ─────────────────────────────────────────────────────
chat_container = st.container()
with chat_container:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("products"):
                st.divider()
                st.caption(f"🔍 相关商品 ({len(msg['products'])} 个)：")
                cols = st.columns(min(len(msg["products"]), 3))
                for j, p in enumerate(msg["products"]):
                    with cols[j % 3]:
                        render_product_card(p)

# ── Input area ────────────────────────────────────────────────────
col_text, col_img = st.columns([4, 1])
with col_img:
    image_b64 = render_image_upload()

with col_text:
    prompt = st.chat_input(
        "请输入您的购物需求，或上传图片找相似商品..." if not image_b64
        else "对上传的图片补充说明（可选，直接回车以图搜物）"
    )

if prompt or image_b64:
    # ── Process input ─────────────────────────────────────────────
    display_msg = prompt or "帮我找类似商品"
    user_msg = {
        "role": "user",
        "content": display_msg,
        "products": [],
    }
    if image_b64:
        user_msg["image"] = True
    st.session_state.messages.append(user_msg)

    with chat_container:
        with st.chat_message("user"):
            st.markdown(display_msg)
            if image_b64:
                st.caption("📷 已上传图片")

        with st.chat_message("assistant"):
            if st.session_state.streaming:
                # ── Streaming mode ────────────────────────────────
                reply_placeholder = st.empty()
                thinking_placeholder = st.empty()
                reply_text = ""
                products = []

                for event in api.chat_stream(
                    prompt or "帮我找类似商品",
                    st.session_state.session_id,
                    image_b64,
                ):
                    etype = event.get("type")

                    if etype == "thinking":
                        thinking_placeholder.info(event.get("content", ""))
                    elif etype == "token":
                        reply_text += event.get("content", "")
                        reply_placeholder.markdown(reply_text + "▌")
                    elif etype == "products":
                        products = event.get("content", [])
                        thinking_placeholder.empty()
                    elif etype == "done":
                        reply_placeholder.markdown(reply_text)
                        thinking_placeholder.empty()
                        break
                    elif etype == "error":
                        thinking_placeholder.empty()
                        st.error(f"出错了: {event.get('content', '')}")
                        break

                # Show products after streaming completes
                if products:
                    st.divider()
                    st.caption(f"🔍 为您找到 {len(products)} 个相关商品：")
                    cols = st.columns(min(len(products), 3))
                    for j, p in enumerate(products):
                        with cols[j % 3]:
                            render_product_card(p)
            else:
                # ── Sync mode (fallback) ──────────────────────────
                with st.spinner("正在帮您搜寻商品..."):
                    result = api.chat_sync(
                        prompt or "帮我找类似商品",
                        st.session_state.session_id,
                        image_b64,
                    )
                if result.get("error"):
                    st.error(f"出错了: {result['error']}")
                st.markdown(result.get("reply", ""))
                if result.get("products"):
                    st.divider()
                    st.caption(f"🔍 相关商品 ({len(result['products'])} 个)：")
                    cols = st.columns(min(len(result["products"]), 3))
                    for j, p in enumerate(result["products"]):
                        with cols[j % 3]:
                            render_product_card(p)
                products = result.get("products", [])
                reply_text = result.get("reply", "")

    # Save assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": reply_text,
        "products": products,
    })
    # Clear image upload after processing
    if image_b64:
        st.rerun()
