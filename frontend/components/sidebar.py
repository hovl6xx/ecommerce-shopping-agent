"""Sidebar component."""
import streamlit as st


def render_sidebar(api_client):
    with st.sidebar:
        st.title("⚙️ 设置")

        # API Status
        st.subheader("服务状态")
        try:
            health = api_client.health_check()
            if health and health.get("status") == "ok":
                st.success(f"🟢 服务正常 | 商品数: {health.get('products_indexed', 0)}")
            else:
                st.warning("🟡 服务异常")
        except Exception:
            st.error("🔴 无法连接到后端服务")

        st.divider()

        # Streaming toggle
        st.subheader("对话模式")
        st.session_state.streaming = st.toggle(
            "流式输出 (逐字显示)",
            value=st.session_state.get("streaming", True),
            help="开启后回复将逐字显示，体验更流畅",
        )

        st.divider()

        # Clear conversation
        if st.button("🗑️ 清除对话", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        st.divider()

        # Tips
        st.markdown("""
        **💡 试试这样问：**
        - 推荐一款2000元以内的降噪耳机
        - 华为和小米的旗舰手机哪个好？
        - 适合学生党的轻薄本推荐
        - 1000元左右的家用吸尘器

        **📷 也支持上传图片找同款！**
        """)

        st.divider()
        st.caption("基于 AI 的智能导购 | v0.2.0")
