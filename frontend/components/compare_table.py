"""Comparison table rendering component."""
import streamlit as st
import pandas as pd


def render_comparison(products: list[dict]):
    """Render a structured comparison table from product list."""
    if not products or len(products) < 2:
        return

    st.subheader("📊 商品对比")

    # Build comparison data
    rows = []
    for p in products:
        features = p.get("features", [])
        rows.append({
            "商品": p.get("name", "未知"),
            "品牌": p.get("brand", ""),
            "价格": f"¥{p.get('price', 0):,.0f}",
            "类别": p.get("category", ""),
            "卖点": "、".join(features[:3]) if features else "暂无",
        })

    df = pd.DataFrame(rows)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "商品": st.column_config.TextColumn(width="medium"),
            "价格": st.column_config.TextColumn(width="small"),
            "卖点": st.column_config.TextColumn(width="large"),
        },
    )

    # Highlight recommendation
    st.info("💡 **推荐建议**: 对比以上商品，根据性价比和用户口碑综合判断，建议优先考虑价格适中、功能全面的款式。")
