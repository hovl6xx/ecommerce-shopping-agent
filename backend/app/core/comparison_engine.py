"""Product comparison engine for Phase 3.

Generates structured comparison tables with LLM assistance.
"""
from backend.app.llm.qwen_client import QwenClient
from backend.app.retrieval.hybrid_search import HybridSearch

COMPARE_PROMPT = """你是电商导购专家。请对比以下商品，帮用户做出决策。

用户关注点：{query}

商品信息：
{products}

请按以下格式输出（Markdown）：

### 📊 商品对比

| 维度 | {product_names} |
|------|{separator}|
| 价格 | {price_row} |
| 核心配置 | {spec_row} |
| 优势 | {advantage_row} |
| 适合人群 | {audience_row} |

### ✅ 推荐建议
（2-3句话综合分析，给出明确的购买建议）

### ⚠️ 注意事项
（如有需要提醒的点，列出1-2条）
"""


class ComparisonEngine:
    def __init__(self):
        self.llm = QwenClient()
        self.search = HybridSearch()

    def compare(self, query: str, session_id: str = "default") -> dict:
        """Run comparison pipeline: extract products -> LLM compare -> structured output.

        Returns dict with: markdown_table, recommendation, products
        """
        # Step 1: Search for products to compare
        products = self.search.search(query, top_k=5)
        if len(products) < 2:
            return {
                "reply": "需要至少两款商品才能进行对比，请提供更具体的商品名称或需求。",
                "products": products,
                "markdown_table": None,
            }

        # Step 2: Extract product names for table header
        product_names = [p.get("name", "未知")[:12] for p in products]
        name_row = " | ".join(product_names)
        separator = "|".join(["------" for _ in product_names])
        price_row = " | ".join([f"¥{p.get('price',0):.0f}" for p in products])

        # Step 3: Build product descriptions for LLM
        product_descs = []
        for p in products:
            desc = (
                f"商品: {p.get('name','')}\n"
                f"品牌: {p.get('brand','')}\n"
                f"价格: ¥{p.get('price',0):.0f}\n"
                f"类别: {p.get('category','')}\n"
                f"描述: {p.get('description','')[:200]}"
            )
            product_descs.append(desc)

        prompt = COMPARE_PROMPT.format(
            query=query,
            products="\n\n".join(product_descs),
            product_names=name_row,
            separator=separator,
            price_row=price_row,
            spec_row=" | ".join([p.get("description", "")[:30] for p in products]),
            advantage_row=" | ".join(["、".join(p.get("features", [])[:2]) for p in products]),
            audience_row=" | ".join(["..." for _ in products]),
        )

        try:
            reply = self.llm.chat(
                [{"role": "user", "content": prompt}],
            )
        except Exception:
            # Fallback: build simple table
            reply = self._build_simple_table(products, query)

        return {
            "reply": reply,
            "products": products,
            "markdown_table": reply,
        }

    @staticmethod
    def _build_simple_table(products: list[dict], query: str) -> str:
        """Fallback: build a simple comparison without LLM."""
        lines = ["### 商品对比\n"]
        lines.append("| 商品 | 品牌 | 价格 | 类别 |")
        lines.append("|------|------|------|------|")
        for p in products:
            lines.append(f"| {p.get('name','')[:20]} | {p.get('brand','')} | ¥{p.get('price',0):.0f} | {p.get('category','')} |")

        lines.append(f"\n> 以上是根据「{query}」为您找到的相关商品，供您对比参考。")
        return "\n".join(lines)
