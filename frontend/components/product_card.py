"""Product card rendering component."""
import streamlit as st


def render_product_card(product: dict):
    """Render a single product as a card."""
    name = product.get("name", "未知商品")
    brand = product.get("brand", "")
    category = product.get("category", "")
    price = product.get("price", 0)
    description = product.get("description", "")
    score = product.get("score")
    image_url = product.get("image_url", "")
    features = product.get("features", [])

    with st.container(border=True):
        # Title row
        st.markdown(f"**{name}**")

        # Meta row
        meta_cols = st.columns([1, 1])
        with meta_cols[0]:
            st.caption(f"{brand} | {category}")
        with meta_cols[1]:
            price_color = "red" if price > 3000 else "green"
            st.markdown(f"<span style='color:{price_color};font-weight:bold;font-size:1.1em'>¥{price:,.0f}</span>", unsafe_allow_html=True)

        # Score bar
        if score is not None:
            st.progress(min(max(score, 0), 1), text=f"匹配度: {score:.0%}")

        # Description
        if description:
            st.caption(description[:120] + ("..." if len(description) > 120 else ""))

        # Feature tags
        if features:
            tags = " · ".join(features[:3])
            st.caption(f"✨ {tags}")
